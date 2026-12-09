# Squelch

Introduced in API/radio **0.8.0**. **Deployed on BOATPI5 on 2026-12-09** in
release `voice-upgrade-20261209`, API/radio 0.9.0; see the [deployment record](../testing/2026-12-09-deployment.md). Earlier releases behave as
described under [Before 0.8.0](#before-080). **Nobody has listened to the new
detector yet.** What was tested:
[2026-12-09 record](../testing/2026-12-09-squelch.md). This is item 2 of the
[Claude upgrade plan](../../CLAUDE%20REVIEW/CLAUDE-UPGRADE.md).

## How it works from 0.8.0

The squelch setting is a level in dB above the local noise. Audio passes while
the gate is open.

- **Reading.** Every 21 ms block the receiver compares the power in the tuned
  channel with the noise 24–60 kHz either side of it, using sixteen spectra that
  cover the whole block. Both come from the same samples, so a broadband burst
  of interference raises both and does not open the gate.
- **Smoothing.** The reading is smoothed over about 100 ms. A change of 3 dB or
  more in one block is followed at once, so a clear signal opens the gate on its
  first block (21 ms) and a signal that ends is noticed as quickly.
- **Opening and closing.** The gate opens when the smoothed reading reaches the
  setting. It closes 1.5 dB below the setting (for settings under 3, at half the
  setting), so a signal near the threshold is not chopped.
- **Hang time.** After the reading falls below the closing level the gate stays
  open 0.4 seconds. This leaves a short noise tail after each transmission, as
  conventional radios do, and bridges brief fades.
- **0 is always open.** Squelch remains a draft until **Apply receiver
  settings**, as before.
- **Retunes.** Blocks taken while the tuner settles after a retune are ignored
  by the gate, so a tuning transient cannot hold a scan or leave the gate open.

The page's **Above local noise** figure is now the whole-block reading. With no
signal it sits within about half a decibel of 0. Scan and seek hold on the gate,
and the Recent activity list uses the smoothed reading, so noise alone is no
longer logged as activity.

## Choosing a setting

With the new detector, noise alone did not open a gate set anywhere from 1 to
6 dB in the offline tests. Low settings such as 3 are therefore usable for weak
stations; raise it only to exclude signals you do not want to hear. These
figures come from synthetic noise. Real interference is not steady noise, and
the owner's listening on DCA Tower at squelch 3 and 6 is still owed.

## Before 0.8.0

The detector up to 0.6.0 read only the last 1.3 ms of each block, with no
smoothing, hysteresis or hang time. On noise alone it opened a 3 dB gate roughly
100 times a minute and a 4 dB gate roughly 25 times a minute, and it chopped
signals near the threshold. That is why squelch 6 or higher, or 0, was advised
before this release, and it applies again after a rollback.

## Limits

- The hang time and hysteresis are fixed values in the receiver
  (`dsp.Squelch`), not page settings.
- A carrier only just above the setting can take up to about a quarter of a
  second to open the gate.
- An interfering carrier inside the channel opens the gate like any signal.
- A strong signal in the 24–60 kHz reference region raises the noise reference
  only if it fills more than half of it; the reference is a median.
- Levels are relative digital levels, not calibrated field strength.

## Deployment and rollback

Deployed in `voice-upgrade-20261209`; see [current release and rollback](README.md#current-release-and-rollback).
The change is in the radio image (`dsp.py`, `live.py`) plus one sentence of help
text. No stored file or setting changes. On BOATPI5 the whole-block reading
adds about 0.65 ms to each 21 ms block; see the [deployment record](../testing/2026-12-09-deployment.md).
