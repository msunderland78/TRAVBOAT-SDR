# ADR 0007: Converter headroom readout and gain measurement

Accepted 2026-12-09 at the owner's request: item 1 of the
[Claude upgrade plan](../../CLAUDE%20REVIEW/CLAUDE-UPGRADE.md). Implemented in
source as API/radio 0.7.0; not yet deployed or checked on BOATPI5.

The owner could not tell when the dongle was clipping or which RF gain was best.
The receiver already counted samples at the converter's rails but never showed
them, and the audio leveler makes loudness useless as a guide. See the
[review](../../CLAUDE%20REVIEW/REVIEW.md).

## Decision

**Measure the converter on every block.** Publish the raw peak, the wideband
level and an exact count of rail samples (codes 0, 1, 254, 255) beside the
existing fraction. Publish the reference noise scaled to the channel filter's
noise bandwidth, so that channel level minus noise floor is a signal-above-noise
figure built from the whole block instead of its last 1.3 ms.

**Summarise in the receiver, not the browser.** A window keeps two-second power
averages and ten-second worst-case holds and classifies the converter as ok,
close (under 6 dB of headroom) or clipping (any rail hit). Every browser sees
the same definition. The window resets on each retune or settings change.

**Add one bounded receiver action, `gain_sweep`.** It is accepted only during
single-frequency listening in the requesting section, under the existing
controller, revision, age and heartbeat checks, and only when enough listening
time remains. It steps through the tuner's reported gains with a 0.3-second
settle and a 1.5-second measurement each, restarting acquisition per step as a
scan does. The receiver reports `scanning` with an explicit reason and delivers
no audio. The listening deadline is not extended.

**Never change the operator's setting.** The step gain goes to the tuner only;
the stored gain setting is untouched, so completion, Stop, a new task, a lost
website heartbeat, a device error and the timer all return to it without
special handling. Settings sent with the request are ignored. Recovery still
returns to idle and never resumes RF.

**Suggest, do not apply.** With a steady signal the suggestion is the lowest
gain within 1 dB of the best averaged signal above noise. Otherwise it is
labelled noise-floor-only: the lowest gain whose noise floor is 10 dB above the
converter's own floor, which bounds the converter's noise contribution to under
0.5 dB. Steps with any rail hit are excluded. The page offers the value as a
draft in the RF gain selector; Apply receiver settings remains the only way to
change gain.

## Consequences

- No new container, permission, dependency, stored file or schema change. The
  published observation grows by about 6 kB with a 29-step result and stays
  under half of the API reader's 64 kB limit.
- A measurement interrupts listening for about a minute. It is explicit,
  labelled and cancellable.
- The result is held in memory for the life of the radio service, one at a time.
  A rolling log is a separate item of the upgrade plan.
- The classification of steady against intermittent signals is a heuristic; the
  page says what it assumed.
- Step timing, restart overhead, CPU use and behaviour with real signals must be
  checked on BOATPI5 before this is accepted. Keep the previous images and
  selectors for rollback. See [operations](../operations/gain.md).
