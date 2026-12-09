# FM de-emphasis — 2026-12-09

Source version API/radio **0.9.0**, item 4 of the
[Claude upgrade plan](../../CLAUDE%20REVIEW/CLAUDE-UPGRADE.md). Operations:
[de-emphasis](../operations/deemphasis.md).

**Everything below ran on the workstation with synthetic FM signals. Nothing was
built, deployed or run on BOATPI5, no receiver was opened or tuned, and nobody
has listened to it.**

## What was run

| Check | Result |
| --- | --- |
| `make test` (lint and 71 tests; 5 new in `tests/test_deemphasis.py`, 1 new API test) | Pass |
| `make test-gain` (Chromium 159, Firefox 159, WebKit 27.2), now including the setting | Pass |
| `make test-waterfall` (same three engines) | Pass |
| `make check`, `git diff --check` | Pass |

## Audio response

An FM carrier carrying 300 Hz, 1 kHz and 3 kHz tones at equal deviation, that is
without a transmitter's pre-emphasis, was demodulated with the stage off and on.
Levels are compared inside each signal because the audio leveler scales the
whole signal.

| Tone | Change relative to 1 kHz | Ideal 6 dB per octave |
| --- | --- | --- |
| 300 Hz | +8.9 dB | +10.5 dB |
| 1 kHz | 0 dB | 0 dB |
| 3 kHz | −9.3 dB | −9.5 dB |

The stage's gain at 1 kHz is exactly one and its corner is at 212 Hz.

## Hiss

A carrier with a 1 kHz tone at 3 kHz deviation in noise, measuring the tone
against the remaining noise from 300 to 3,400 Hz:

| Carrier over channel noise | Off | On | Improvement |
| --- | --- | --- | --- |
| about 15 dB | 22.6 dB | 28.3 dB | 5.7 dB |
| about 21 dB | 28.7 dB | 34.4 dB | 5.7 dB |
| about 27 dB | 34.7 dB | 40.4 dB | 5.7 dB |
| about 33 dB | 40.7 dB | 46.4 dB | 5.7 dB |

This is the reduction in noise for the same 1 kHz level. It is not a measurement
of speech quality.

## Setting

- Off by default in the DSP and in the receiver. AM never gets the stage.
- In the receiver engine: applied only when a command asks for it; a command
  without the field keeps the current choice; text and numbers are refused;
  applying keeps the listening deadline and gain; a gain measurement ignores it;
  an Aircraft task does not use it and the choice stays for the next FM task.
- API: accepts true, false or nothing; refuses anything else; forwards nothing
  as "keep".
- Page, in three engines: the control exists on Marine VHF and Marine Weather
  and not on Aircraft Voice; it opens showing the applied state; choosing On
  shows *Changes not applied* and sends nothing; Apply sends one `settings`
  command with the choice on the current frequency; the applied state then
  reads On, and the other FM page opens showing On. No horizontal overflow at
  390 px.

## Cost

With the setting Off the DSP path is unchanged. On adds one first-order filter
over 1,024 samples a block, which was not separately timed.

## Not tested

- Any listening. The plan requires the owner's A/B comparison on a continuous
  weather channel before this becomes the default.
- Real transmitters, whose pre-emphasis this assumes; the sources were read as
  search summaries only.
- Signals near the FM threshold.
- BOATPI5 image build and behaviour.
