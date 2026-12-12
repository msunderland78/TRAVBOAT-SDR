# Channel recordings — 2026-12-12

Source version API/radio **0.10.0**, the first step of item 3 of the
[Claude upgrade plan](../../CLAUDE%20REVIEW/CLAUDE-UPGRADE.md). Operations:
[recording](../operations/recording.md). Decision:
[ADR 0008](../decisions/0008-channel-recordings.md).

**Everything below ran on the workstation with synthetic signals and a fake
device. Nothing was built, deployed or run on BOATPI5, and no receiver was
opened, tuned or recorded.** BOATPI5 still runs 0.9.0.

## What was run

| Check | Result |
| --- | --- |
| `make test` (lint and 84 tests; 12 new in `tests/test_recording.py`, 1 new API test) | Pass |
| `make test-gain` (Chromium 159, Firefox 159, WebKit 27.2), now including the Record panel | Pass |
| `make test-waterfall` (same three engines) | Pass |
| `make check`, `git diff --check` | Pass |

## The demodulator split changed no output

`NFM.process` now hands its channel samples to `audio_from_channel`. Before any
other change, the new file and the deployed one (`e99f151`) were fed the same 60
seeded blocks each of AM, NFM and NFM with de-emphasis, with squelch 0, 3 and 6
and settling blocks mixed in. PCM bytes and every metric were identical.

## Recorder behaviour (fake device, real engine)

| Case | Result |
| --- | --- |
| Look-back before any request | Held in memory; no file or directory created |
| `record` with 100 blocks held, 5 s more | Saved 335 contiguous blocks in order, oldest first; checksum matches; frequency, mode, squelch, note and per-block readings recorded |
| Effect on reception | Listening timer, audio epoch and device starts unchanged; state stayed receiving |
| Look-back length | Stops growing at 30 s; cleared by a retune |
| Stop receiver, Apply settings, gain measurement, timer expiry | Each ends the recording, keeps the 70 blocks captured, labels it ended early |
| Finish recording now | Saved; reception untouched |
| Idle, other section, scan, Marine VHF, other browser, other browser with takeover | Refused (409 or 422); control not transferred |
| Length 4, 61 or non-integer; note over 120 characters; second `record` while running | Refused |
| Storage limit reached; too little free disk | Refused with 507 |
| Unfinished file left by a power loss | Removed at start; saved recordings found again after restart |
| Status with eight recordings and 120-character notes | Six listed, under 3 kB, accepted by the website's status model |

## Replay gives the audio that was heard

A synthetic weak AM call (two tones on a carrier in noise, starting 0.2 s before
the button) was received by the engine with the real AM demodulator at squelch 3
and recorded. The same raw blocks through a second demodulator gave the audio a
listener would have heard. `scripts/replay_recording.py` reproduced it from the
saved files to within 2 of 32,767 on every sample; the difference is the 32-bit
storage. The gate was closed before the call and open during it in both. Replay
at squelch 0 gave an always-open result from the same input, and a file with
altered samples was refused on its checksum.

## Page (three engines)

Disabled with the reason when the receiver is stopped or another browser has
control; Ready with the look-back length when listening; the command carries the
chosen length and trimmed note; listening state and Apply stay available while
recording; Finish saves and the recording appears in the list with storage used.
The panel is absent from Marine VHF and Marine Weather. No overflow at 390 px.

## Not tested

- Anything on BOATPI5: the ARM64 build, recording during real reception, CPU and
  memory while the look-back is held, write timing on its storage.
- A real transmission. The synthetic call shows the files are sufficient to
  reproduce the audio path, not how speech sounds.
- Dropped samples inside a recording. The record carries the queue-drop counter
  at start and end, but a discontinuity is not marked in the samples.
- Physical Safari, iPhone, iPad and TV browsers.
