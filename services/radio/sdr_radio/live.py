"""Single USB owner, serialized receive commands and bounded local PCM fan-out."""

import asyncio
from collections import OrderedDict, deque
import json
import logging
from logging.handlers import RotatingFileHandler
import os
from pathlib import Path
import queue
import signal
import time
import uuid

from .__main__ import Receiver, atomic_write
from .calibration import load_calibration, save_calibration
from .device import Device, DeviceError
from .dsp import NFM, AM
from .measure import (
    SWEEP_MEASURE_SECONDS,
    SWEEP_SETTLE_SECONDS,
    LevelWindow,
    quantization_floor_dbfs,
    recommend_gain,
    step_block,
    summarize_step,
    sweep_seconds,
)
from .record import (
    AFTER_SECONDS_DEFAULT,
    AFTER_SECONDS_MAX,
    AFTER_SECONDS_MIN,
    Recorder,
    RecordingError,
)

RECORD_MODULES = {"aircraft-voice"}  # recordings serve the AM audio comparison only


class CommandError(Exception):
    def __init__(self, status, message):
        self.status, self.message = status, message


def frequency_valid(hz, module):
    if type(hz) is not int:
        return False
    if module == "marine-weather":
        return hz in range(162400000, 162550001, 25000)
    if module == "aircraft-voice":
        return 118000000 <= hz <= 136975000 and hz % 25000 == 0
    return module == "marine-vhf" and (
        156000000 <= hz <= 162025000
        and hz % 25000 == 0
        and hz not in {156525000, 161975000, 162025000}
    )


class LiveReceiver(Receiver):
    def __init__(self, factory, target, clock=time.monotonic, *, calibration_path=None, serial=None):
        super().__init__(factory, clock)
        self.target = target
        self.calibration_path, self.serial = calibration_path, serial
        calibration_ppm, calibration_error = load_calibration(calibration_path, serial)
        self.data.update(
            calibration_ppm=calibration_ppm,
            calibration_error=calibration_error,
            boot_id=str(uuid.uuid4()),
            revision=0,
            epoch=0,
            owner=None,
            owner_client_id=None,
            scan=None,
            metrics=None,
            history=[],
            queue_dropped_samples=0,
            acquisition_enabled=False,
            weather_comparison=None,
            gain_sweep=None,
            deemphasis=False,
            recording=None,
            recordings=None,
        )
        self.recorder = Recorder(Path(target).parent / "recordings")
        self.owner_key = None
        self.clients = set()
        self.receipts = OrderedDict()
        self.api_instance = None
        self.api_seen = 0
        self.dsp = None
        self.started_samples = 0
        self.last_sample = 0
        self.publish_at = 0
        self.settle_until = 0
        self.ends_at = 0
        self.scan = None
        self.sweep = None
        self.levels = None
        self.gain_db = None
        self.ppm = calibration_ppm
        self.squelch_db = 6
        self.deemphasis = False  # NFM only; off until the owner has compared it by ear
        self.history = deque(maxlen=40)
        self.last_history_at = 0
        self.fatal_error = None

    def snapshot(self):
        metrics = self.data.get("metrics")
        if metrics and self.levels:
            metrics = {**metrics, **self.levels.summary(self.clock())}
        return {
            **self.data,
            "metrics": metrics,
            "observed_at": time.time(),
            "uptime_seconds": round(self.clock() - self.started),
            "history": list(self.history),
            "recording": self.recorder.progress() or self.data.get("recording"),
            "recordings": self.recorder.summary(),
            "remaining_seconds": max(0, round(self.ends_at - self.clock())) if self.dsp else None,
        }

    def publish(self):
        atomic_write(self.target, self.snapshot())

    def flush_audio(self):
        self.data["epoch"] += 1
        for client in list(self.clients):
            while not client.empty():
                client.get_nowait()
            client.put_nowait(None)
        self.clients.clear()

    def end_recording(self, end, reason):
        """Close a running recording, keeping what was captured."""
        record = self.recorder.finish(end, reason, {
            "queue_dropped_samples_end": self.device.dropped_samples if self.device else None,
        })
        if record:
            self.data["recording"] = record

    def interrupt_recording(self, reason):
        """Reception is changing: end any recording and forget the look-back."""
        self.end_recording("interrupted", reason)
        self.recorder.reset()

    def start_recording(self, c):
        """Save the look-back and keep recording. Changes nothing about reception."""
        seconds = c.get("record_seconds", AFTER_SECONDS_DEFAULT)
        if type(seconds) is not int or not AFTER_SECONDS_MIN <= seconds <= AFTER_SECONDS_MAX:
            raise CommandError(
                422, f"Recording length must be {AFTER_SECONDS_MIN}–{AFTER_SECONDS_MAX} seconds"
            )
        note = c.get("note") or ""
        if not isinstance(note, str) or len(note) > 120:
            raise CommandError(422, "The note must be 120 characters or fewer")
        identity = self.data["identity"] or {}
        try:
            self.recorder.start({
                "task": self.data["task"],
                "frequency_hz": self.data["frequency_hz"],
                "mode": self.data["mode"],
                "rf_bandwidth_hz": self.data["rf_bandwidth_hz"],
                "gain_db": self.gain_db,
                "tuner_agc": self.gain_db is None,
                "ppm": self.ppm,
                "squelch_db": self.squelch_db,
                "note": " ".join(note.split()),
                "operator": str(c.get("operator", "Operator"))[:80],
                "backend_version": self.data["backend_version"],
                "driver_revision": self.data["driver_revision"],
                "tuner": identity.get("tuner"),
                "queue_dropped_samples_start": self.device.dropped_samples,
            }, seconds)
        except RecordingError as error:
            raise CommandError(error.status, error.message) from error
        self.data["recording"] = None

    def stop_task(self, reason="Receiver stopped by operator."):
        self.interrupt_comparison()
        self.interrupt_gain_sweep()
        self.interrupt_recording(reason)
        if self.device:
            self.device.stop()
        self.flush_audio()
        self.dsp = None
        self.levels = None
        self.scan = None
        self.owner_key = None
        self.data.update(
            state="idle" if self.device else "absent",
            reason=reason,
            task=None,
            frequency_hz=None,
            mode=None,
            rf_bandwidth_hz=None,
            rtl_agc=None,
            tuner_agc=None,
            acquisition_enabled=False,
            owner=None,
            owner_client_id=None,
            metrics=None,
            scan=None,
        )
        self.data["revision"] += 1

    def interrupt_comparison(self):
        comparison = self.data.get("weather_comparison")
        if comparison and comparison["state"] == "running":
            comparison.update(state="interrupted", ended_at=time.time())

    def interrupt_gain_sweep(self):
        record = self.data.get("gain_sweep")
        if record and record["state"] == "running":
            record.update(state="interrupted", ended_at=time.time(), current_gain_db=None)
        self.sweep = None

    def start_gain_sweep(self, hz):
        """Measure every reported gain step on the confirmed carrier, then restore.

        The operator's gain setting (self.gain_db) is never changed here; each step
        is applied to the tuner only, and every exit path tunes with self.gain_db.
        """
        steps = sorted(set(self.data["identity"]["gain_steps_db"]))
        bandwidth = getattr(self.dsp, "noise_bandwidth_hz", self.data["rf_bandwidth_hz"])
        self.sweep = {"steps": steps, "index": 0, "hz": hz, "blocks": [], "next_at": 0}
        self.data["gain_sweep"] = {
            "state": "running",
            "started_at": time.time(),
            "ended_at": None,
            "task": self.data["task"],
            "frequency_hz": hz,
            "mode": self.data["mode"],
            "restore_gain_db": self.gain_db,
            "ppm": self.ppm,
            "steps": len(steps),
            "gain_min_db": steps[0],
            "gain_max_db": steps[-1],
            "step_seconds": SWEEP_MEASURE_SECONDS,
            "noise_bandwidth_hz": round(bandwidth),
            "ideal_floor_dbfs": round(quantization_floor_dbfs(bandwidth), 1),
            "current_gain_db": steps[0],
            "results": [],
            "recommendation": None,
        }
        self.gain_sweep_step()

    def gain_sweep_step(self):
        sweep, record = self.sweep, self.data["gain_sweep"]
        gain = sweep["steps"][sweep["index"]]
        self.interrupt_recording("A gain measurement started.")
        self.flush_audio()
        self.device.start(sweep["hz"], gain, self.ppm)
        self.dsp = AM() if record["mode"] == "AM" else NFM()
        self.levels = LevelWindow()
        now = self.clock()
        self.last_sample = now
        self.settle_until = now + SWEEP_SETTLE_SECONDS
        sweep.update(blocks=[], next_at=self.settle_until + SWEEP_MEASURE_SECONDS)
        record["current_gain_db"] = gain
        restore = (
            "automatic gain" if self.gain_db is None else f"{self.gain_db:.1f} dB"
        )
        self.data.update(
            state="scanning",
            metrics=None,
            rtl_agc=False,
            tuner_agc=False,
            reason=(
                f"Measuring gain step {sweep['index'] + 1} of {len(sweep['steps'])} "
                f"({gain:.1f} dB); audio is paused. The receiver returns to {restore} "
                "when the measurement ends."
            ),
        )

    def gain_sweep_measure(self, now, metrics, samples):
        sweep, record = self.sweep, self.data["gain_sweep"]
        block = step_block(metrics, samples)
        if block:
            sweep["blocks"].append(block)
        if now < sweep["next_at"]:
            return
        gain = sweep["steps"][sweep["index"]]
        record["results"].append({**summarize_step(gain, sweep["blocks"]), "at": time.time()})
        sweep["index"] += 1
        if sweep["index"] < len(sweep["steps"]):
            self.gain_sweep_step()
            return
        record.update(
            state="complete",
            ended_at=time.time(),
            current_gain_db=None,
            recommendation=recommend_gain(record["results"], record["noise_bandwidth_hz"]),
        )
        self.sweep = None
        self.tune(sweep["hz"])
        self.data["reason"] = (
            "Gain measurement complete; listening again at the gain that was set before. "
            "Nothing was changed. Review the result before applying a different gain."
        )

    def tune(self, hz):
        self.interrupt_recording("The receiver was retuned or its settings were applied.")
        self.flush_audio()
        self.device.start(hz, self.gain_db, self.ppm)
        mode = "AM" if self.data["task"] == "aircraft-voice" else "NFM"
        self.dsp = AM() if mode == "AM" else NFM(deemphasis=self.deemphasis)
        self.levels = LevelWindow()
        self.last_sample = self.clock()
        self.settle_until = self.clock() + 0.15
        self.data["deemphasis"] = self.deemphasis  # the NFM setting; AM never uses it
        self.data.update(
            frequency_hz=hz, mode=mode, acquisition_enabled=True, metrics=None,
            rf_bandwidth_hz=2 * self.dsp.cutoff_hz,
            rtl_agc=False, tuner_agc=self.gain_db is None,
        )
        self.data["identity"] = self.device.describe()
        self.data["configured_gain_db"] = self.gain_db
        self.data["squelch_db"] = self.squelch_db
        if self.scan:
            self.scan.update(
                phase="searching", next_at=self.clock() + self.scan["dwell"], last_signal=0
            )
            self.data.update(
                state="scanning", reason="Scanning the selected voice channels; listening has gaps."
            )
        else:
            self.data.update(
                state="receiving",
                reason="Receiving live samples; audible traffic depends on the signal.",
            )

    def command(self, c):
        if c.get("kind") == "heartbeat":
            instance = c.get("instance")
            if not isinstance(instance, str) or len(instance) > 80:
                raise CommandError(422, "Invalid API instance")
            if self.api_instance and instance != self.api_instance and self.dsp:
                self.stop_task("Website service restarted; receiver returned to idle.")
            self.api_instance, self.api_seen = instance, self.clock()
            return {"ok": True}
        if c.get("kind") != "command":
            raise CommandError(422, "Unknown receiver request")
        request_id = c.get("request_id")
        if not isinstance(request_id, str) or not 8 <= len(request_id) <= 80:
            raise CommandError(422, "Invalid request identifier")
        encoded = json.dumps({k: v for k, v in c.items() if k != "sent_at"}, sort_keys=True)
        if request_id in self.receipts:
            previous, result = self.receipts[request_id]
            if previous != encoded:
                raise CommandError(409, "Request identifier was already used for another command")
            return result
        if (
            c.get("boot_id") != self.data["boot_id"]
            or c.get("expected_revision") != self.data["revision"]
        ):
            raise CommandError(409, "Receiver changed. Refresh its state and try again.")
        if (
            not isinstance(c.get("sent_at"), (int, float))
            or not -2 <= time.time() - c["sent_at"] <= 5
        ):
            raise CommandError(409, "Receiver command expired")
        action, module = c.get("action"), c.get("module")
        if action not in {
            "tune", "scan", "seek", "compare", "stop", "settings", "resume", "gain_sweep",
            "record", "record_stop",
        } or module not in {
            "marine-vhf",
            "marine-weather",
            "aircraft-voice",
        }:
            raise CommandError(422, "Unsupported receive task")
        if action == "compare" and module != "marine-weather":
            raise CommandError(422, "Channel comparison is available for weather radio")
        if action in {"settings", "resume"} and (
            self.data["task"] != module or (self.scan and self.scan.get("compare")) or self.sweep
        ):
            raise CommandError(409, "Stop or finish the current task before changing these settings")
        if action == "gain_sweep" and self.sweep:
            raise CommandError(409, "A gain measurement is already running. Stop receiver cancels it.")
        if action == "gain_sweep" and (not self.dsp or self.data["task"] != module or self.scan):
            raise CommandError(
                409, "Start reception on one frequency in this section before measuring gain steps"
            )
        if action in {"record", "record_stop"}:
            if module not in RECORD_MODULES:
                raise CommandError(422, "Recording is available for aircraft voice only")
            if not self.dsp or self.data["task"] != module or self.scan or self.sweep:
                raise CommandError(
                    409, "Listen on one aircraft frequency before recording; scans cannot be recorded"
                )
            if action == "record_stop" and not self.recorder.active:
                raise CommandError(409, "No recording is running")
        if not isinstance(c.get("controller"), str) or len(c["controller"]) != 64:
            raise CommandError(422, "Invalid controller identity")
        if (
            self.owner_key
            and self.owner_key != c["controller"]
            and action != "stop"
            and c.get("takeover") is not True
        ):
            raise CommandError(
                409, "Another browser controls the receiver. Use Take control explicitly."
            )
        if action == "stop":
            self.stop_task()
        elif action in {"record", "record_stop"}:
            # Recording never transfers control and never touches reception or its timer.
            if self.owner_key != c["controller"]:
                raise CommandError(
                    409, "Another browser controls the receiver. Take control before recording."
                )
            if action == "record":
                self.start_recording(c)
            else:
                self.end_recording("complete", "Finished early by the operator.")
            self.data["revision"] += 1
        else:
            if not self.device or self.data["identity"] is None:
                raise CommandError(503, "The receiver is not ready")
            if self.clock() - self.api_seen > 10:
                raise CommandError(503, "Website control heartbeat is unavailable")
            hz = (
                c.get("frequency_hz")
                if action in {"tune", "scan", "seek", "compare"}
                else self.data["frequency_hz"]
            )
            if action == "gain_sweep":
                # A measurement keeps every applied setting; drafts in the request are ignored.
                c = {
                    **c,
                    "squelch_db": self.squelch_db,
                    "gain_db": self.gain_db,
                    "ppm": self.ppm,
                    "deemphasis": self.deemphasis,
                    "duration_seconds": self.data["duration_seconds"],
                }
            if not frequency_valid(hz, module):
                hint = {
                    "marine-weather": "Choose one of the seven weather carriers from 162.400 to 162.550 MHz.",
                    "aircraft-voice": "Choose a U.S. 25 kHz carrier from 118.000 to 136.975 MHz. 8.33 kHz channel labels are not enabled.",
                    "marine-vhf": "Choose a marine voice carrier; DSC and AIS have separate data modes.",
                }
                raise CommandError(
                    422, hint[module]
                )
            squelch = c.get("squelch_db", self.squelch_db)
            gain = c.get("gain_db", self.gain_db)
            ppm = self.ppm if c.get("ppm") is None else c["ppm"]
            if type(squelch) not in {int, float} or not 0 <= squelch <= 30:
                raise CommandError(422, "Squelch must be 0–30 dB")
            if type(ppm) is not int or not -100 <= ppm <= 100:
                raise CommandError(422, "Correction must be -100–100 ppm")
            if gain is not None and (
                type(gain) not in {int, float} or gain not in self.data["identity"]["gain_steps_db"]
            ):
                raise CommandError(422, "Gain must be one of the reported tuner settings")
            deemphasis = self.deemphasis if c.get("deemphasis") is None else c["deemphasis"]
            if type(deemphasis) is not bool:
                raise CommandError(422, "De-emphasis must be on or off")
            duration = c.get("duration_seconds", 1800)
            if type(duration) is not int or not 10 <= duration <= 3600:
                raise CommandError(422, "Duration must be 10–3600 seconds")
            new_scan = None
            if action in {"scan", "seek", "compare"}:
                frequencies = list(range(162400000, 162550001, 25000)) if action == "compare" else c.get("frequencies")
                if (
                    not isinstance(frequencies, list)
                    or not 2 <= len(frequencies) <= 32
                    or not all(frequency_valid(f, module) for f in frequencies)
                ):
                    raise CommandError(422, "Select 2–32 voice frequencies to scan")
                frequencies = list(dict.fromkeys(frequencies))
                if len(frequencies) < 2 or (squelch == 0 and action != "compare"):
                    raise CommandError(
                        422, "Scanning requires distinct channels and squelch above zero"
                    )
                dwell, hang = (1.0, 2.0) if action == "compare" else (c.get("dwell_seconds", 0.8), c.get("hang_seconds", 2.0))
                if (
                    type(dwell) not in {int, float}
                    or type(hang) not in {int, float}
                    or not 0.4 <= dwell <= 3
                    or not 0.5 <= hang <= 5
                ):
                    raise CommandError(422, "Scan dwell/hold settings are outside bounds")
                new_scan = {
                    "frequencies": frequencies,
                    "index": 0,
                    "dwell": dwell,
                    "hang": hang,
                    "seek": action == "seek",
                    "visited": 0,
                    "compare": action == "compare",
                    "measurements": [],
                }
                hz = frequencies[0]
            if action == "resume" and not self.scan:
                raise CommandError(409, "There is no scan to resume")
            if action == "settings" and not self.dsp:
                raise CommandError(409, "Start a listening task before applying receiver settings")
            if action == "gain_sweep":
                if not self.data["identity"]["gain_steps_db"]:
                    raise CommandError(409, "This tuner reports no manual gain steps to measure")
                needed = sweep_seconds(len(set(self.data["identity"]["gain_steps_db"])))
                if self.ends_at - self.clock() < needed + 5:
                    raise CommandError(
                        409,
                        f"A gain measurement needs about {round(needed)} seconds of listening "
                        "time. Start reception again, then measure.",
                    )
            self.gain_db, self.ppm, self.squelch_db = gain, ppm, squelch
            self.deemphasis = deemphasis
            self.interrupt_comparison()
            self.interrupt_gain_sweep()
            if action == "compare":
                self.data["weather_comparison"] = {
                    "state": "running", "started_at": time.time(), "ended_at": None,
                    "gain_db": gain, "ppm": ppm, "results": [], "best_frequency_hz": None,
                }
            self.owner_key = c["controller"]
            self.data.update(
                owner=str(c.get("operator", "Operator"))[:80],
                owner_client_id=str(c.get("client_id", ""))[:80],
                task=module,
            )
            if action == "resume":
                self.scan["index"] = (self.scan["index"] + 1) % len(self.scan["frequencies"])
                hz = self.scan["frequencies"][self.scan["index"]]
            elif action not in {"settings", "gain_sweep"}:
                self.scan = new_scan
                self.ends_at = self.clock() + duration
                self.data["duration_seconds"] = duration
                self.started_samples = self.device.sample_count
            if action == "gain_sweep":
                self.start_gain_sweep(hz)
            else:
                self.tune(hz)
            if ppm != self.data["calibration_ppm"] or self.data["calibration_error"]:
                try:
                    save_calibration(self.calibration_path, self.serial, ppm)
                except OSError as error:
                    self.ppm = self.data["calibration_ppm"]
                    self.stop_task("Calibration could not be saved; receiver stopped.")
                    self.publish()
                    raise CommandError(503, "Calibration could not be saved; previous saved value retained.") from error
                self.data.update(calibration_ppm=ppm, calibration_error=None)
            self.data["revision"] += 1
        result = {
            "ok": True,
            "request_id": request_id,
            "revision": self.data["revision"],
            "boot_id": self.data["boot_id"],
        }
        self.receipts[request_id] = (encoded, result)
        while len(self.receipts) > 128:
            self.receipts.popitem(last=False)
        logging.getLogger("commands").info(
            json.dumps(
                {
                    "at": time.time(),
                    "request_id": request_id,
                    "operator": c.get("operator"),
                    "action": action,
                    "frequency_hz": self.data["frequency_hz"],
                    "revision": self.data["revision"],
                }
            )
        )
        self.publish()
        return result

    def process(self, raw):
        now = self.clock()
        # The DSP is told about the settle so a retune transient cannot open the squelch.
        pcm, metrics = self.dsp.process(raw, self.squelch_db, settling=now < self.settle_until)
        self.last_sample = now
        self.data.update(
            samples_acquired=self.device.sample_count - self.started_samples,
            queue_dropped_samples=self.device.dropped_samples,
            metrics=metrics,
        )
        if now < self.settle_until:
            return
        if self.levels:
            self.levels.add(now, metrics, len(raw))
        if self.sweep:
            self.gain_sweep_measure(now, metrics, len(raw))
            return
        channel = getattr(self.dsp, "last_channel", None)
        if channel is not None and self.data["task"] in RECORD_MODULES and not self.scan:
            # Look-back held in memory only; it reaches storage when the operator records.
            done = self.recorder.add(time.time(), channel, {
                "ratio": float(f"{self.dsp.last_ratio:.6g}"),
                "squelch_open": bool(metrics["squelch_open"]),
                "clipped_samples": int(metrics.get("clipped_samples", 0)),
            })
            if done:
                self.end_recording("complete", "Reached the selected length.")
        if self.scan and self.scan.get("compare"):
            scan = self.scan
            scan["measurements"].append((metrics["signal_dbfs"], metrics["above_noise_db"]))
            self.data["scan"] = {k: scan[k] for k in ("frequencies", "index", "phase", "dwell", "hang", "seek", "compare")}
            self.data["reason"] = f"Comparing weather channel {scan['index'] + 1} of 7; audio is paused."
            if now >= scan["next_at"]:
                measurements = scan["measurements"]
                comparison = self.data["weather_comparison"]
                comparison["results"].append({
                    "frequency_hz": self.data["frequency_hz"], "at": time.time(),
                    "signal_dbfs": round(sum(m[0] for m in measurements) / len(measurements), 1),
                    "above_noise_db": round(sum(m[1] for m in measurements) / len(measurements), 1),
                })
                scan["index"] += 1
                scan["measurements"] = []
                if scan["index"] == len(scan["frequencies"]):
                    best = max(comparison["results"], key=lambda m: m["above_noise_db"])
                    comparison.update(state="complete", ended_at=time.time(), best_frequency_hz=best["frequency_hz"])
                    self.scan = None
                    self.data["scan"] = None
                    self.tune(best["frequency_hz"])
                    self.data["reason"] = "Comparison complete; listening to the highest measured signal above noise. Check its audio and forecast area."
                else:
                    self.tune(scan["frequencies"][scan["index"]])
            return
        if self.scan:
            scan = self.scan
            if metrics["squelch_open"]:
                scan["last_signal"] = now
                scan["phase"] = "holding"
                if scan["seek"]:
                    self.scan = None
                    self.data.update(
                        state="receiving",
                        scan=None,
                        reason="Seek found activity; listening on this carrier.",
                    )
                else:
                    self.data.update(
                        state="holding",
                        reason="Scan holding on activity; Resume skips this carrier.",
                    )
            elif scan["phase"] == "holding" and now - scan["last_signal"] < scan["hang"]:
                pass
            elif now >= scan["next_at"]:
                scan["visited"] += 1
                if scan["seek"] and scan["visited"] >= len(scan["frequencies"]):
                    self.stop_task(
                        "Seek completed with no signal above the selected squelch threshold."
                    )
                    return
                scan["index"] = (scan["index"] + 1) % len(scan["frequencies"])
                self.tune(scan["frequencies"][scan["index"]])
                return
        if self.scan:
            self.data["scan"] = {
                k: self.scan[k] for k in ("frequencies", "index", "phase", "dwell", "hang", "seek")
            }
        # Activity uses the reading the squelch uses, so noise alone is not logged.
        if metrics["squelch_level_db"] >= max(3, self.squelch_db) and now - self.last_history_at >= 1:
            self.history.appendleft(
                {
                    "at": time.time(),
                    "frequency_hz": self.data["frequency_hz"],
                    "signal_dbfs": metrics["signal_dbfs"],
                    "above_noise_db": metrics["squelch_level_db"],
                }
            )
            self.last_history_at = now
        if self.data["state"] != "scanning":
            for client in list(self.clients):
                if client.full():
                    while not client.empty():
                        client.get_nowait()
                    client.put_nowait(None)
                    self.clients.discard(client)
                else:
                    client.put_nowait(pcm)

    async def run(self):
        while True:
            try:
                if self.fatal_error:
                    raise RuntimeError(self.fatal_error)
                if not self.dsp:
                    self.tick()
                elif self.clock() - self.api_seen > 10:
                    self.stop_task("Website service heartbeat lost; receiver returned to idle.")
                elif self.clock() >= self.ends_at:
                    self.stop_task("Selected listening duration ended.")
                elif self.device.read_result is not None or self.clock() - self.last_sample > 3:
                    raise DeviceError(self.device.read_result or -99, "USB acquisition stopped")
                else:
                    for _ in range(8):
                        try:
                            raw = self.device.samples.get_nowait()
                        except queue.Empty:
                            break
                        self.process(raw)
                        if not self.dsp:
                            break
            except (DeviceError, OSError) as error:
                self.stop_task("Receiver acquisition failed; returning to idle after recovery.")
                self.close()
                self.data.update(
                    state=getattr(error, "state", "error"),
                    reason=str(error),
                    identity=None,
                    opened_at=None,
                )
                self.retry_at = self.clock() + 10
            if self.clock() >= self.publish_at:
                self.publish()
                self.publish_at = self.clock() + 0.5
            await asyncio.sleep(0.02 if self.dsp else 0.25)


async def serve(engine, socket_path):
    connections = set()

    async def handle(reader, writer):
        if len(connections) >= 12:
            writer.close()
            return
        connections.add(writer)
        audio_queue = None
        try:
            line = await asyncio.wait_for(reader.readline(), 3)
            request = json.loads(line)
            if not isinstance(request, dict):
                raise CommandError(422, "Expected an object")
            if request.get("kind") == "audio":
                if (
                    not engine.dsp
                    or request.get("epoch") != engine.data["epoch"]
                    or request.get("boot_id") != engine.data["boot_id"]
                ):
                    raise CommandError(409, "Audio epoch changed")
                if len(engine.clients) >= 2:
                    raise CommandError(429, "Audio adapter limit reached")
                audio_queue = asyncio.Queue(maxsize=8)
                engine.clients.add(audio_queue)
                writer.write(b'{"ok":true,"sample_rate":24000,"channels":1}\n')
                await writer.drain()
                while True:
                    pcm = await asyncio.wait_for(audio_queue.get(), 4)
                    if pcm is None:
                        break
                    writer.write(pcm)
                    await asyncio.wait_for(writer.drain(), 1)
            else:
                response = engine.command(request)
                writer.write(json.dumps(response).encode() + b"\n")
                await writer.drain()
        except CommandError as error:
            logging.getLogger("commands").info(
                json.dumps(
                    {
                        "at": time.time(),
                        "outcome": "rejected",
                        "status": error.status,
                        "reason": error.message,
                        "request_id": str(request.get("request_id", ""))[:80],
                    }
                )
            )
            writer.write(
                json.dumps({"ok": False, "status": error.status, "detail": error.message}).encode()
                + b"\n"
            )
            await writer.drain()
        except DeviceError as error:
            engine.stop_task("Receiver command failed; acquisition stopped.")
            engine.close()
            engine.data.update(
                state=getattr(error, "state", "error"),
                identity=None,
                reason=str(error),
                opened_at=None,
            )
            engine.retry_at = engine.clock() + 10
            engine.publish()
            writer.write(
                b'{"ok":false,"status":503,"detail":"Receiver command failed; acquisition stopped."}\n'
            )
            await writer.drain()
        except RuntimeError as error:
            engine.fatal_error = str(error)
        except ValueError, TimeoutError, ConnectionError, asyncio.LimitOverrunError:
            pass
        finally:
            if audio_queue:
                engine.clients.discard(audio_queue)
            connections.discard(writer)
            writer.close()
            try:
                await writer.wait_closed()
            except OSError:
                pass

    socket_path.unlink(missing_ok=True)
    server = await asyncio.start_unix_server(handle, str(socket_path), limit=8192)
    socket_path.chmod(0o660)
    return server


async def main():
    target = Path(os.environ["SDR_RADIO_STATE"])
    audit = logging.getLogger("commands")
    audit.setLevel(logging.INFO)
    audit.addHandler(
        RotatingFileHandler(target.parent / "commands.jsonl", maxBytes=262144, backupCount=2)
    )
    serial = os.environ["SDR_DEVICE_SERIAL"]
    engine = LiveReceiver(lambda: Device(serial), target,
                          calibration_path=target.parent / "calibration.json", serial=serial)
    stop = asyncio.Event()
    for sig in (signal.SIGINT, signal.SIGTERM):
        asyncio.get_running_loop().add_signal_handler(sig, stop.set)
    server = await serve(engine, Path(os.environ["SDR_RADIO_SOCKET"]))
    worker = asyncio.create_task(engine.run())
    stopper = asyncio.create_task(stop.wait())
    try:
        done, _ = await asyncio.wait([worker, stopper], return_when=asyncio.FIRST_COMPLETED)
        if worker in done:
            worker.result()
    finally:
        worker.cancel()
        stopper.cancel()
        server.close()
        await server.wait_closed()
        engine.stop_task("Receiver service stopped.")
        engine.close()
        engine.data.update(state="stopped", identity=None)
        engine.publish()


if __name__ == "__main__":
    asyncio.run(main())
