# Channel recordings for audio comparison

Introduced in API/radio **0.10.0**. **Deployed on BOATPI5 on 2026-12-12** in
release `recording-20261212`; see the
[deployment record](../testing/2026-12-12-deployment.md). Nothing has been
recorded yet. What was tested offline: [2026-12-12 record](../testing/2026-12-12-recording.md). Decision:
[ADR 0008](../decisions/0008-channel-recordings.md). This is the first step of
item 3 of the [Claude upgrade plan](../../CLAUDE%20REVIEW/CLAUDE-UPGRADE.md),
which the owner approved on 2026-12-12.

## What it is for

Item 3 changes how aircraft AM audio is processed. Live transmissions never
repeat, so two versions cannot be compared fairly on the air. A recording keeps
the radio samples of a real weak transmission so that every version can be
replayed on identical input and compared by ear and by measurement.

## Using it

On **Aircraft Voice**, while listening on one frequency, the panel **Record for
audio comparison** has:

- **Keep recording for** 15, 30 or 60 seconds more.
- **Note**, optional, up to 120 characters, for example *weak aircraft on the
  ground*.
- **Save last 30 s & keep recording.** The receiver holds the last 30 seconds of
  this frequency in memory. Pressing the button saves them and continues for the
  chosen length, so a weak call can be kept after it has been heard.
- **Finish recording now** ends it early and saves it.

Listening continues unchanged while it records. Recording never retunes, never
changes gain, squelch or calibration, does not pause audio and does not extend
the listening timer.

A recording ends, and what was captured is kept, when it reaches its length, on
Finish, on Stop receiver, on a retune or Apply receiver settings, when a gain
measurement starts, when the listening timer runs out and when the service
stops. Anything other than its length or Finish is listed as *ended early*.

It is refused when the receiver is idle, in another section, scanning, running a
gain measurement, or controlled by another browser. Recording never takes
control; use Take control & apply settings first.

Useful clips for item 3: weak aircraft, aircraft on the ground, one strong tower
call for reference and 30 seconds of an empty channel for the noise. Record at
the squelch and gain normally used; the squelch setting does not affect what is
saved.

## What is saved

Two files per recording in `recordings/` inside the radio state directory
(`/var/lib/travboat-sdr/radio-state/recordings` on BOATPI5):

- `aircraft-<Hz>-<UTC time>.cf32`: the channel's samples at 48,000 per second,
  complex 32-bit floats, taken after the 8 kHz channel filter and before
  demodulation. About 23 MB a minute.
- The same name with `.json`: frequency, mode, gain, calibration, squelch, times,
  the note, the operator, a checksum and, for every 21 ms block, the squelch
  reading, the gate state and the rail-hit count.

It is **not** audio, and it is not the full 1.5 MHz the dongle hears: only the
one tuned channel. That is enough for demodulation, leveling and noise
reduction. It is not enough to test a noise blanker or a different channel
filter, which need the wide capture.

## Limits

- 30 seconds of look-back and at most 60 seconds after the button: 90 seconds,
  about 35 MB, per recording.
- **512 MB** for all recordings together. A recording that could exceed it is
  refused, as is one that would leave less than 1 GB free on the disk.
- The look-back is memory only (about 12 MB) and is discarded on every retune,
  Apply, Stop and timer expiry. Nothing reaches storage without the button.
- The page lists the six newest recordings and the storage used. It cannot play
  or remove them. Collecting and removing them from BOATPI5 is done over SSH
  when the owner asks; nothing is uploaded anywhere.
- Recordings are private runtime data. They are never committed; `*.cf32` and
  `*.wav` are Git-ignored.

## Replaying one offline

```sh
.venv/bin/python scripts/replay_recording.py local/recordings/NAME.json --info
.venv/bin/python scripts/replay_recording.py local/recordings/NAME.json --output NAME.wav
```

The script checks the checksum, then runs the samples through the same
demodulator, voice filter, leveler and squelch as live reception and writes
24 kHz mono audio. `--squelch` replays with a different setting. It opens no
USB device. The replay starts from a fresh demodulator, so the first second or
two differs slightly from what was heard while the leveler settles.

## Not established

The recorder was smoke-tested on BOATPI5 in a throwaway container with
synthetic input. Recording while really listening, its CPU and memory cost
then, write timing on the device's storage, and whether real recordings replay
as they were heard are untested until the owner makes the first recording.
