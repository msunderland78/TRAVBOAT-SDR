#!/usr/bin/env python3
"""Replay a saved channel recording through the receiver's audio path, offline.

Run: .venv/bin/python scripts/replay_recording.py RECORDING.json [--output FILE.wav]
         [--squelch DB] [--info]

Reads a recording made by the Aircraft page (a .cf32 file with its .json beside
it), runs it through the same demodulator, voice filter, leveler and squelch as
live reception, and writes 24 kHz mono audio. It opens no USB device and contacts
nothing. The audio starts from a fresh demodulator, so its first second or two
differs slightly from what was heard live while the leveler settles.
"""

import argparse
import hashlib
import json
from pathlib import Path
import sys
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "services/radio"))

import numpy as np  # noqa: E402

from sdr_radio.dsp import AM, AUDIO_RATE, NFM  # noqa: E402
from sdr_radio.record import BLOCK_SAMPLES, FORMAT  # noqa: E402


def load(path):
    """Return (metadata, complex64 samples) after checking format, length and checksum."""
    sidecar = Path(path).with_suffix(".json")
    meta = json.loads(sidecar.read_text())
    if meta.get("format") != FORMAT:
        raise ValueError(f"{sidecar.name} is not a {FORMAT} recording")
    data = sidecar.with_suffix(".cf32").read_bytes()
    if hashlib.sha256(data).hexdigest() != meta["sha256"]:
        raise ValueError("The samples do not match the checksum recorded with them")
    samples = np.frombuffer(data, dtype="<c8")
    if len(samples) != meta["blocks"] * BLOCK_SAMPLES:
        raise ValueError("The sample file is not the length its record states")
    return meta, samples


def replay(meta, samples, squelch_db=None, demodulator=None):
    """Audio as float samples in -1..1, and the squelch state for each block."""
    dsp = demodulator or (AM() if meta["mode"] == "AM" else NFM())
    squelch = meta["squelch_db"] if squelch_db is None else squelch_db
    audio, opened = [], []
    for index, ratio in enumerate(meta["per_block"]["ratio"]):
        block = samples[index * BLOCK_SAMPLES : (index + 1) * BLOCK_SAMPLES]
        out, is_open, _ = dsp.audio_from_channel(block, ratio, squelch)
        audio.append(out)
        opened.append(is_open)
    return np.concatenate(audio), opened


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("recording", type=Path)
    parser.add_argument("--output", type=Path, help="WAV file to write (default: beside the recording)")
    parser.add_argument("--squelch", type=float, help="squelch in dB; default is the recorded setting")
    parser.add_argument("--info", action="store_true", help="describe the recording and write nothing")
    args = parser.parse_args()
    meta, samples = load(args.recording)
    ratio = np.array(meta["per_block"]["ratio"])
    print(f"{meta['frequency_hz'] / 1e6:.3f} MHz {meta['mode']} · {meta['seconds']} s "
          f"({meta['seconds_before']} before, {meta['seconds_after']} after) · "
          f"gain {meta['gain_db']} dB · squelch {meta['squelch_db']} dB · ended: {meta['end']}")
    print(f"above noise: median {10 * np.log10(np.median(ratio)):.1f} dB, "
          f"highest {10 * np.log10(ratio.max()):.1f} dB · "
          f"rail hits in {int(np.count_nonzero(meta['per_block']['clipped_samples']))} blocks"
          + (f" · note: {meta['note']}" if meta.get("note") else ""))
    if args.info:
        return
    audio, opened = replay(meta, samples, args.squelch)
    output = args.output or args.recording.with_suffix(".wav")
    with wave.open(str(output), "wb") as target:
        target.setnchannels(1)
        target.setsampwidth(2)
        target.setframerate(AUDIO_RATE)
        target.writeframes((audio * 32767).astype("<i2").tobytes())
    print(f"wrote {output} · squelch open for {100 * np.mean(opened):.0f} % of the recording")


if __name__ == "__main__":
    main()
