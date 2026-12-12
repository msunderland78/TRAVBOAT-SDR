"""Short, explicit channel recordings for offline audio comparison. No USB access.

A recording holds the 48 kHz channel samples the demodulator was given, taken
after the channel filter and before demodulation, with the per-block squelch
reading beside them. Replaying one through `dsp.NFM.audio_from_channel` follows
the live audio path. It is not audio and not the wide 1.5 MHz capture.

Nothing here starts on its own: a look-back buffer is held in memory while one
frequency is being heard, and it reaches storage only when the operator asks.
"""

from collections import deque
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import time

CHANNEL_RATE = 48000
BLOCK_SAMPLES = 1024  # one 21.3 ms block of channel samples
BYTES_PER_SAMPLE = 8  # complex64: float32 I then float32 Q, little-endian
LOOKBACK_SECONDS = 30
AFTER_SECONDS_MIN, AFTER_SECONDS_DEFAULT, AFTER_SECONDS_MAX = 5, 30, 60
MAX_TOTAL_BYTES = 512 * 1024 * 1024  # every saved recording together
MIN_FREE_BYTES = 1024 * 1024 * 1024  # leave the rest of the disk alone
LISTED = 6  # newest recordings named in the published status
FORMAT = "travboat-channel-iq-1"


class RecordingError(Exception):
    def __init__(self, status, message):
        self.status, self.message = status, message


class Recorder:
    def __init__(self, directory, max_total_bytes=MAX_TOTAL_BYTES, min_free_bytes=MIN_FREE_BYTES):
        self.directory = Path(directory)
        self.max_total_bytes, self.min_free_bytes = max_total_bytes, min_free_bytes
        self.lookback = deque(maxlen=round(LOOKBACK_SECONDS * CHANNEL_RATE / BLOCK_SAMPLES))
        self.active = None
        self.error = None
        try:
            # Only this module's own unfinished files, left by a crash or power loss.
            for leftover in self.directory.glob(".*.part"):
                leftover.unlink()
        except OSError:
            pass
        self.library = self.scan()

    def scan(self):
        clips = []
        try:
            for sidecar in sorted(self.directory.glob("*.json")):
                try:
                    meta = json.loads(sidecar.read_text())
                    size = sidecar.with_suffix(".cf32").stat().st_size
                except OSError, ValueError:
                    continue
                clips.append({
                    "name": sidecar.stem,
                    "at": meta.get("started_at"),
                    "frequency_hz": meta.get("frequency_hz"),
                    "seconds": meta.get("seconds"),
                    "bytes": size,
                    "end": meta.get("end"),
                    "note": str(meta.get("note", ""))[:120],
                })
        except OSError:
            pass
        return clips

    def summary(self):
        return {
            "count": len(self.library),
            "bytes": sum(clip["bytes"] for clip in self.library),
            "limit_bytes": self.max_total_bytes,
            "lookback_seconds": round(len(self.lookback) * BLOCK_SAMPLES / CHANNEL_RATE, 1),
            "lookback_limit_seconds": LOOKBACK_SECONDS,
            "recent": self.library[-LISTED:][::-1],
            "error": self.error,
        }

    def reset(self):
        """Forget the look-back; samples from before a retune belong to another signal."""
        self.lookback.clear()

    def add(self, at, channel, block):
        """Take one block. Returns True when an active recording has reached its length."""
        if len(channel) != BLOCK_SAMPLES:
            return False
        entry = (at, channel.astype("<c8").tobytes(), block)
        self.lookback.append(entry)
        if not self.active:
            return False
        try:
            self.write(entry)
        except OSError as error:
            self.error = f"Recording stopped: storage error ({error.strerror or 'write failed'})."
            self.discard()
            return False
        return self.active["blocks"] >= self.active["target_blocks"]

    def write(self, entry):
        active = self.active
        active["file"].write(entry[1])
        active["hash"].update(entry[1])
        active["blocks"] += 1
        for key, value in entry[2].items():
            active["per_block"].setdefault(key, []).append(value)

    def start(self, meta, after_seconds):
        if self.active:
            raise RecordingError(409, "A recording is already running")
        longest = (LOOKBACK_SECONDS + after_seconds) * CHANNEL_RATE * BYTES_PER_SAMPLE
        used = sum(clip["bytes"] for clip in self.library)
        if used + longest > self.max_total_bytes:
            raise RecordingError(
                507, "Recording storage is full. Saved recordings must be collected and removed first."
            )
        try:
            self.directory.mkdir(mode=0o755, exist_ok=True)
            if shutil.disk_usage(self.directory).free - longest < self.min_free_bytes:
                raise RecordingError(507, "Too little free disk space to record safely")
            held = list(self.lookback)
            started = held[0][0] if held else time.time()
            requested = time.time()
            base = "{}-{}-{}".format(
                meta["task"].split("-")[0], meta["frequency_hz"],
                time.strftime("%Y%m%dT%H%M%SZ", time.gmtime(requested)),
            )
            name, attempt = base, 1
            while (self.directory / (name + ".json")).exists():
                attempt += 1
                name = f"{base}-{attempt}"
            part = self.directory / f".{name}.part"
            self.active = {
                "name": name, "part": part, "file": part.open("wb"), "hash": hashlib.sha256(),
                "blocks": 0, "per_block": {}, "started_at": started, "requested_at": requested,
                "before_blocks": len(held), "meta": meta, "after_seconds": after_seconds,
                "target_blocks": len(held) + math.ceil(after_seconds * CHANNEL_RATE / BLOCK_SAMPLES),
            }
            for entry in held:
                self.write(entry)
        except OSError as error:
            self.discard()
            raise RecordingError(503, "Recording storage is unavailable") from error
        self.error = None
        return self.progress()

    def progress(self):
        active = self.active
        if not active:
            return None
        seconds = lambda blocks: round(blocks * BLOCK_SAMPLES / CHANNEL_RATE, 1)  # noqa: E731
        return {
            "state": "running",
            "name": active["name"],
            "requested_at": active["requested_at"],
            "frequency_hz": active["meta"]["frequency_hz"],
            "seconds_before": seconds(active["before_blocks"]),
            "seconds_after": seconds(active["blocks"] - active["before_blocks"]),
            "seconds_after_target": active["after_seconds"],
            "note": active["meta"].get("note", ""),
        }

    def discard(self):
        active, self.active = self.active, None
        if active:
            try:
                active["file"].close()
                active["part"].unlink(missing_ok=True)
            except OSError:
                pass

    def finish(self, end, reason, extra=None):
        """Close the active recording and keep it. Returns its record, or None."""
        active = self.active
        if not active:
            return None
        if not active["blocks"]:
            self.discard()
            return None
        seconds = lambda blocks: round(blocks * BLOCK_SAMPLES / CHANNEL_RATE, 2)  # noqa: E731
        sidecar = {
            "format": FORMAT,
            "samples": "complex64 little-endian, I then Q, one channel",
            "sample_rate_hz": CHANNEL_RATE,
            "block_samples": BLOCK_SAMPLES,
            "stage": "after the channel filter, before demodulation; carrier at 0 Hz",
            **active["meta"],
            **(extra or {}),
            "started_at": active["started_at"],
            "requested_at": active["requested_at"],
            "seconds_before": seconds(active["before_blocks"]),
            "seconds_after": seconds(active["blocks"] - active["before_blocks"]),
            "seconds": seconds(active["blocks"]),
            "blocks": active["blocks"],
            "end": end,
            "end_reason": reason,
            "sha256": active["hash"].hexdigest(),
            "per_block": active["per_block"],
        }
        target = self.directory / (active["name"] + ".cf32")
        try:
            active["file"].flush()
            os.fsync(active["file"].fileno())
            active["file"].close()
            temporary = self.directory / f".{active['name']}.json.part"
            temporary.write_text(json.dumps(sidecar))
            active["part"].chmod(0o644)
            temporary.chmod(0o644)
            active["part"].replace(target)
            temporary.replace(target.with_suffix(".json"))
        except OSError as error:
            self.error = f"Recording was not saved: storage error ({error.strerror or 'write failed'})."
            self.discard()
            return {"state": "failed", "name": active["name"], "ended_at": time.time(),
                    "reason": self.error}
        self.active = None
        self.library = self.scan()
        return {
            "state": "saved" if end == "complete" else end,
            "name": active["name"],
            "ended_at": time.time(),
            "frequency_hz": active["meta"]["frequency_hz"],
            "seconds_before": sidecar["seconds_before"],
            "seconds_after": sidecar["seconds_after"],
            "seconds": sidecar["seconds"],
            "bytes": active["blocks"] * BLOCK_SAMPLES * BYTES_PER_SAMPLE,
            "note": active["meta"].get("note", ""),
            "reason": reason,
        }
