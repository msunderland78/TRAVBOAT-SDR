"""Level averages, converter holds and the gain-step measurement. No USB access.

Everything here is arithmetic on the per-block metrics that the DSP already
publishes. Levels are relative digital levels, never calibrated field strength.
"""

from collections import deque
import math

from .dsp import IQ_RATE

AVERAGE_SECONDS = 2.0  # channel level and above-noise averages
HOLD_SECONDS = 10.0  # worst-case converter peak and rail hits; clipping is brief
HEADROOM_CLOSE_DB = 6.0  # less than this between the largest sample and the rails

SWEEP_SETTLE_SECONDS = 0.3
SWEEP_MEASURE_SECONDS = 1.5
SWEEP_RESTART_ALLOWANCE_SECONDS = 0.4  # per step, for the time-remaining check only

SIGNAL_PRESENT_DB = 3.0  # averaged (signal + noise) / noise that counts as a signal
STEADY_SPREAD_DB = 6.0  # largest 10th-to-90th percentile block spread of a steady signal
STEADY_MARGIN_DB = 5.0  # a steady signal cannot change faster than the gain, plus this
WITHIN_BEST_DB = 1.0  # choose the lowest gain this close to the best signal above noise
NOISE_RISE_DB = 10.0  # noise floor this far above the converter's floor costs under 0.5 dB


def power(db):
    return 10 ** (db / 10)


def decibels(value):
    return 10 * math.log10(max(value, 1e-15))


def quantization_floor_dbfs(noise_bandwidth_hz):
    """Ideal 8-bit converter noise in the channel bandwidth, on the channel-level scale."""
    per_complex_sample = 2 * (1 / 12) / 128**2
    return decibels(per_complex_sample * noise_bandwidth_hz / IQ_RATE)


class LevelWindow:
    """Short power averages and worst-case holds of the DSP's per-block metrics."""

    def __init__(self, average_seconds=AVERAGE_SECONDS, hold_seconds=HOLD_SECONDS):
        self.average_seconds, self.hold_seconds = average_seconds, hold_seconds
        self.blocks = deque()

    def add(self, at, metrics, samples):
        try:
            entry = (
                at,
                power(metrics["signal_dbfs"]),
                power(metrics["noise_dbfs"]),
                float(metrics["adc_peak_dbfs"]),
                int(metrics["clipped_samples"]),
                samples,
            )
        except KeyError, TypeError, ValueError:
            return  # A block without converter metrics cannot be averaged.
        self.blocks.append(entry)
        while at - self.blocks[0][0] > self.hold_seconds:
            self.blocks.popleft()

    def summary(self, at):
        held = [b for b in self.blocks if at - b[0] <= self.hold_seconds]
        if not held:
            return {}
        recent = [b for b in held if at - b[0] <= self.average_seconds] or held[-1:]
        signal = sum(b[1] for b in recent) / len(recent)
        noise = sum(b[2] for b in recent) / len(recent)
        peak = max(b[3] for b in held)
        clipped = sum(b[4] for b in held)
        samples = sum(b[5] for b in held)
        headroom = max(0.0, -peak)
        state = "clipping" if clipped else "close" if headroom < HEADROOM_CLOSE_DB else "ok"
        return {
            "signal_dbfs_avg": round(decibels(signal), 1),
            "noise_dbfs_avg": round(decibels(noise), 1),
            "above_noise_db_avg": round(max(0.0, decibels(signal / max(noise, 1e-15))), 1),
            "average_seconds": round(min(self.average_seconds, at - recent[0][0]), 1),
            "adc_peak_hold_dbfs": round(peak, 1),
            "adc_headroom_db": round(headroom, 1),
            "clipped_hold_samples": clipped,
            "clipped_hold_fraction": round(clipped / samples, 7) if samples else 0.0,
            "hold_seconds": round(min(self.hold_seconds, at - held[0][0]), 1),
            "converter_state": state,
        }


def sweep_seconds(steps):
    """Upper estimate of a gain measurement's duration, for the time-remaining check."""
    return steps * (
        SWEEP_SETTLE_SECONDS + SWEEP_MEASURE_SECONDS + SWEEP_RESTART_ALLOWANCE_SECONDS
    )


def step_block(metrics, samples):
    """Reduce one block's metrics to what a gain step needs; None if incomplete."""
    try:
        return (
            float(metrics["signal_dbfs"]),
            float(metrics["noise_dbfs"]),
            float(metrics["adc_peak_dbfs"]),
            float(metrics["adc_rms_dbfs"]),
            int(metrics["clipped_samples"]),
            samples,
        )
    except KeyError, TypeError, ValueError:
        return None


def summarize_step(gain_db, blocks):
    """One gain step's result from its measured blocks, averaged as power."""
    result = {"gain_db": gain_db, "blocks": len(blocks)}
    if not blocks:
        return {**result, "valid": False}
    signal = sum(power(b[0]) for b in blocks) / len(blocks)
    noise = sum(power(b[1]) for b in blocks) / len(blocks)
    levels = sorted(b[0] for b in blocks)
    low = levels[int(0.1 * (len(levels) - 1))]
    high = levels[int(0.9 * (len(levels) - 1) + 0.5)]
    clipped = sum(b[4] for b in blocks)
    samples = sum(b[5] for b in blocks)
    return {
        **result,
        "valid": True,
        "signal_dbfs": round(decibels(signal), 1),
        "noise_dbfs": round(decibels(noise), 1),
        "above_noise_db": round(max(0.0, decibels(signal / max(noise, 1e-15))), 1),
        "level_spread_db": round(high - low, 1),
        "adc_peak_dbfs": round(max(b[2] for b in blocks), 1),
        "adc_rms_dbfs": round(decibels(sum(power(b[3]) for b in blocks) / len(blocks)), 1),
        "clipped_samples": clipped,
        "clipped_fraction": round(clipped / samples, 7) if samples else 0.0,
    }


def signal_kind(clean):
    """absent, steady or intermittent, judged from the steps without rail hits."""
    present = [r["above_noise_db"] >= SIGNAL_PRESENT_DB for r in clean]
    if not any(present):
        return "absent"
    if any(r["level_spread_db"] > STEADY_SPREAD_DB for r in clean):
        return "intermittent"  # A transmission started or ended inside a step.
    for lower, higher in zip(clean, clean[1:]):
        limit = higher["gain_db"] - lower["gain_db"] + STEADY_MARGIN_DB
        if abs(higher["above_noise_db"] - lower["above_noise_db"]) > limit:
            return "intermittent"  # More change than the gain step can explain.
    if not all(present[present.index(True) :]):
        return "intermittent"  # Heard at a lower gain, then gone at a higher one.
    return "steady"


def recommend_gain(results, noise_bandwidth_hz):
    """Suggest a gain from a completed measurement. Never applied automatically.

    With a steady signal: the lowest gain within WITHIN_BEST_DB of the best averaged
    signal above noise. Otherwise, from the noise floor alone: the lowest gain whose
    floor stands NOISE_RISE_DB above the converter's own floor. Steps with any rail
    hit are never suggested.
    """
    valid = [r for r in results if r.get("valid")]
    clean = [r for r in valid if r["clipped_samples"] == 0]
    clipped = [r["gain_db"] for r in valid if r["clipped_samples"]]
    recommendation = {
        "basis": "none",
        "gain_db": None,
        "signal": "absent",
        "best_above_noise_db": None,
        "converter_floor_dbfs": None,
        "noise_rise_db": None,
        "noise_rise_reached": False,
        "clipped_from_db": min(clipped) if clipped else None,
        "clean_steps": len(clean),
    }
    if not clean:
        return recommendation
    floor = max(
        min(r["noise_dbfs"] for r in clean), quantization_floor_dbfs(noise_bandwidth_hz)
    )
    kind = signal_kind(clean)
    recommendation.update(signal=kind, converter_floor_dbfs=round(floor, 1))
    if kind == "steady":
        best = max(r["above_noise_db"] for r in clean)
        choice = next(r for r in clean if r["above_noise_db"] >= best - WITHIN_BEST_DB)
        recommendation.update(basis="signal", best_above_noise_db=best)
    else:
        risen = [r for r in clean if r["noise_dbfs"] - floor >= NOISE_RISE_DB]
        choice = risen[0] if risen else clean[-1]
        recommendation.update(basis="noise_floor", noise_rise_reached=bool(risen))
    recommendation.update(
        gain_db=choice["gain_db"], noise_rise_db=round(choice["noise_dbfs"] - floor, 1)
    )
    return recommendation
