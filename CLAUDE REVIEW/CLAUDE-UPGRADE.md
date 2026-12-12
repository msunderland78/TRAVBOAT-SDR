# CLAUDE-UPGRADE — proposed upgrade plan

Date: 2026-12-09. Author: Claude (Anthropic), for the owner's decision.
Baseline: release `calibration-20261206`, API/radio 0.6.0, commit `6c4baf5`.

**Status, 2026-12-09:** the owner selected items 1–4, to be built one at a time,
and will discuss items 5–7 afterwards. **Items 1, 2 and 4 are built and, with
the owner's approval, deployed on BOATPI5 as release `voice-upgrade-20261209`,
API/radio 0.9.0** ([record](../docs/testing/2026-12-09-deployment.md)). They
were tested offline and checked idle on the device; none has been measured on a
real signal or heard yet. Item 3 is not started: it needs recordings first,
which is owner decision 2 at the end. The findings behind
each item are in [REVIEW.md](REVIEW.md); the measurements are in
[evidence/](evidence/README.md).

**Status, 2026-12-12:** the owner has used the release and reports that items 1
and 2 "helped a little", that the gain measurement on DCA ATIS suggested 28.0 dB
and later 29.7 dB (adjacent steps, so the runs agree), and that item 4 "worked
great" on weather channels. The owner approved recordings (decision 2) and
asked to start item 3. Its first step, the Record control, was deployed the
same day as release `recording-20261212`, API/radio 0.10.0; see item 3 below.

## Ground rules carried over from this repository

Every item below keeps the existing rules in `AGENTS.md`:

- Receive-only. The bias tee stays locked off. No EEPROM writes.
- One owner of the dongle, explicit take-over, time-bounded sessions. Nothing
  starts, retunes or changes gain on its own; recovery always returns to idle.
- Settings change only on an explicit **Apply**. Display controls never tune RF.
- Build and test offline first. Deploy to BOATPI5 only when the owner says so,
  as a new named release with the previous selectors kept for rollback.
- Recreate only the API and radio containers. Navigation, the gateway, TLS,
  login, the USB policy and Wi-Fi stay untouched.
- Record what was actually tested in `docs/testing/`, update the runbooks and
  the handoff, and keep `README.md` and `AGENTS.md` aligned.
- Commit with joint attribution and push to Gitea only.

## Steps the owner can take today, with no software change

These come straight from the review and need no release.

1. Set squelch to **6**. At 3–4 dB the gate opens on pure noise many times a
   minute. The cost at 6 is that a steady signal only 6 dB above noise is muted
   about 30% of the time, until item 2 is built.
2. Find the gain by hand: squelch 0, tune DCA ATIS 132.650, step the gain up
   with Apply each time, watch **Above local noise** for about 10 seconds per
   step, and go back one step when it stops rising. Expect the answer in the
   20–33 dB range.
3. If the telescopic elements are still extended 3–4 ft each, shorten each to
   about 56–60 cm (22–24 in) for the aircraft band, and try a higher position or
   a window facing the airport.

## Summary of the seven items

| # | Item | What the owner gets | Size |
| --- | --- | --- | --- |
| 1 | Converter headroom, clipping readout and "find best gain" sweep | Clipping becomes visible; the best gain is measured in about a minute instead of guessed | Small to medium |
| 2 | Squelch detector fix | Low squelch settings work without bursts of static or chopped weak signals | Small |
| 3 | AM audio improvements | Quieter gaps between calls; optional noise reduction for weak voices | Medium |
| 4 | FM de-emphasis | Less hiss on marine VHF and weather | Small |
| 5 | Two-stage decimation | A half to two-thirds less CPU for the radio, which makes item 6 affordable | Small to medium |
| 6 | Several channels from one capture | Instant scan within a band, CH 16 priority watch, AIS together with weather | Large, staged |
| 7 | Rolling log of gain and levels | Questions like "did the filter help" can be answered from data | Small |

**Recommended first release: items 1 and 2 together.** They address the two
problems the owner raised, they are small, and item 1 produces the measurements
that every later audio change should be judged against.

## Item 1 — Converter headroom, clipping readout and gain sweep

**Why.** The receiver computes the share of samples at the converter's rails on
every block, but the page never shows it, so clipping cannot be seen. The
readings that are shown come from single 21 ms blocks and jump by about 2 dB,
which makes comparing gain steps by eye slow and unreliable.

**What changes.**

- Receiver ([dsp.py](../services/radio/sdr_radio/dsp.py),
  [live.py](../services/radio/sdr_radio/live.py)): publish the raw converter
  peak and wideband level in dBFS alongside the existing rail fraction; hold the
  worst value for about 10 seconds, because clipping is brief; publish 2-second
  averages of channel level and above-noise next to the instantaneous values.
- Page ([vhf.html](../web/templates/vhf.html),
  [vhf.js](../web/static/vhf.js)): on all three voice pages add
  **Converter headroom** in dB and **Rail hits (last 10 s)** in percent, with
  three plain states: OK, close (less than 6 dB of headroom) and clipping
  (reduce gain).
- A new bounded action, **Find best gain**, modelled on the existing weather
  comparison:
  - runs at the current confirmed frequency, under the same controller and
    revision checks, and is cancelled by Stop;
  - steps through the tuner's reported gain settings for about 1.5 seconds each
    after settling, about a minute in total, with audio paused and labelled;
  - records for each step the quiet-channel level, averaged above-noise,
    converter level and rail fraction;
  - returns to the gain that was set before it started and never changes the
    gain by itself;
  - shows a table and a small chart, and suggests the lowest gain within 1 dB of
    the best averaged above-noise that had zero rail hits. The owner presses
    Apply to use it.
  - On an intermittent channel it labels the result "noise floor only"; it is
    most useful on a continuous signal such as ATIS or a weather channel.

**How it is tested.** Receiver tests with the existing fake device for step
order, cancel, restore and controller conflicts. A synthetic-IQ replay whose
best gain is known in advance. Browser checks on the three engines. On BOATPI5,
one sweep on ATIS and one on a weather channel with the owner present.

**Risk and rollback.** The sweep interrupts listening for about a minute; it is
explicit, labelled and cancellable. Rollback is the previous release selectors.

**Status: built and deployed 2026-12-09 in `voice-upgrade-20261209`; not yet used on a real signal.** See
[operations](../docs/operations/gain.md),
[ADR 0007](../docs/decisions/0007-converter-headroom-and-gain-measurement.md) and
the [test record](../docs/testing/2026-12-09-gain-measurement.md). Details settled
while building:

- Each step is 0.3 s of settling and 1.5 s of measurement; 29 steps take about a
  minute. The action needs about 69 seconds of listening time left.
- The noise floor is published on the channel's own scale, so signal above
  noise is averaged over the whole measurement and not read from single blocks.
- "Noise floor only" results still carry a suggestion: the lowest gain whose
  noise floor stands 10 dB above the converter's own floor. With a steady signal
  the rule is the one above.
- A signal is treated as steady only if it is present at every step after it
  first appears and its changes between steps are explainable by the gain step.
- Every table row has a Draft button, so any measured gain can be tried.
- Receiver tests, the known-answer replay and the three-engine browser check
  pass on the workstation. The two BOATPI5 measurements with the owner present
  are still owed.

## Item 2 — Squelch detector fix

**Why.** The detector measures the last 1.3 ms of each 21 ms block, so on pure
noise it swings high enough to open a 3 dB gate about 100 times a minute and a
4 dB gate about 25 times a minute. There is no hysteresis and no hold time, so
weak signals near the threshold are chopped.

**What changes** ([dsp.py](../services/radio/sdr_radio/dsp.py)).

- Measure signal and noise over the whole block (16 averaged spectra), not one.
- Smooth over about 100 ms, with a fast path so a clear signal still opens the
  gate within one block.
- Close 1.5 dB below the opening threshold, and hold the gate open for 0.4 s
  after the signal drops.
- Use the same smoothed reading for scan and seek holds and for the activity
  history, which today logs noise as activity.
- Keep 0 as "always open" and keep squelch as a draft until Apply.

**Evidence that it works.** A prototype in
[verify_claims.py](evidence/verify_claims.py), run against the same synthetic
input as the current detector:

| Test | Current detector | Proposed detector |
| --- | --- | --- |
| Noise only, gate at 3 dB, opens per minute | 111 | 0 |
| Noise only, gate at 4 dB, opens per minute | 26.5 | 0 |
| Carrier 6 dB above noise, gate at 6 dB, time muted | 33% | 0% |
| Carrier 3 dB above noise, gate at 3 dB, time muted | 20% | 0% |
| Delay before the gate opens on a new carrier | one block | 21 ms typical, up to 85 ms for a carrier only 3 dB above noise |

**How it is tested.** Seeded tests for false opens on noise, continuity on a
weak carrier and opening delay; the existing scan, seek and AM/NFM tests; then
owner listening on DCA Tower at squelch 3 and 6.

**Risk and rollback.** The 0.4 s hold leaves a short noise tail after each
transmission, as conventional radios do; the length can be made a setting.
Rollback is the previous release.

**Status: built and deployed 2026-12-09 in `voice-upgrade-20261209`; not yet used on a real signal.** See
[operations](../docs/operations/squelch.md) and the
[test record](../docs/testing/2026-12-09-squelch.md). Differences from the
prototype above, found while building:

- The prototype smoothed the channel power and the noise reference separately,
  at different speeds. A broadband noise burst would then have opened the gate
  for a moment, so the built detector smooths their ratio, taken from the same
  block.
- The prototype's smoothing would have added up to half a second to the tail
  after a strong signal. A change of 3 dB or more in one block is now followed
  at once, in both directions, so the tail is the 0.4 s hold and no more. The
  same rule replaces the prototype's separate fast-open path.
- Settings under 3 dB close at half the setting, because 1.5 dB below them is
  at or under the noise itself.
- Blocks taken while the tuner settles after a retune reset the gate. Without
  this the hold would have made a scan stop on every channel.
- Measured on the built detector: noise alone never opened a gate set from 1 to
  6 dB in 120 seconds, AM or NFM; weak steady carriers were muted 0 % of the
  time; opening delay 21 ms, up to 256 ms for a carrier 0.4 dB above the gate.
- Owner listening on DCA Tower at squelch 3 and 6 is still owed.

## Item 3 — AM audio improvements

**Why.** Two stages make an empty channel as loud as speech: the envelope is
normalised to the carrier in each 21 ms block, and the leveler then raises
whatever is left toward one target loudness. Normalising per block also changes
the gain in steps 47 times a second. There is no noise reduction.

**What changes.**

1. Track the carrier level continuously, with a fast attack and a slower
   release, instead of taking each block's average.
2. Make the leveler aware of the measured signal above noise, so it does not
   raise an empty channel to speech loudness when squelch is open.
3. Add optional noise reduction with Off, Low and Medium settings. It learns the
   noise while the squelch detector reports no signal. It is Off by default
   until the owner approves it by listening. This is the DNR item already on the
   roadmap. A noise blanker for impulse noise stays a separate feature.
4. Evaluate synchronous AM detection, which the research notes already list as
   a candidate, and adopt it only if it measurably helps weak signals.

**What it needs first.** Short recordings of real weak aircraft transmissions,
so that every variant is judged on identical input, as the repository's own
rule for noise reduction requires. These would be bounded, started explicitly by
the owner, and kept in ignored local storage. Capturing them is an owner
decision listed at the end.

**Status: recording built and deployed 2026-12-12 in `recording-20261212`,
API/radio 0.10.0; nothing recorded yet; no audio variant written yet.** See
the [deployment record](../docs/testing/2026-12-12-deployment.md),
[operations](../docs/operations/recording.md),
[ADR 0008](../docs/decisions/0008-channel-recordings.md) and the
[test record](../docs/testing/2026-12-12-recording.md).

- Aircraft Voice has a Record control: it saves the last 30 seconds of the tuned
  channel and up to 60 more, without touching reception.
- What is saved is the channel's samples before demodulation, so each variant
  below can be replayed on identical input. A replay of a synthetic call
  reproduced the live audio to within rounding.
- Next: the owner records about ten clips; they are collected; then the
  variants are built and compared offline.

**How it is tested.** Each variant against the same recordings, with a measured
voice-to-noise figure and the owner's A/B listening. Speech must not be damaged
at the Low setting.

**Risk and rollback.** Noise reduction can damage weak speech if it is too
strong, which is why it is optional, adjustable and Off by default.

## Item 4 — FM de-emphasis

**Why.** Marine VHF and NOAA weather transmitters boost the higher voice
frequencies before transmission. A receiver is meant to reverse that. This one
does not, so the hiss that FM adds at higher audio frequencies is left in.

**What changes** ([dsp.py](../services/radio/sdr_radio/dsp.py)). Add a
6 dB-per-octave de-emphasis stage after the NFM discriminator, then restore the
overall level. AM is unaffected.

**How it is tested.** A replay test of the audio response, and the owner's A/B
listening on a continuous weather channel before it becomes the default.

**Risk and rollback.** Voices sound slightly less bright. It is a single
mode-specific stage and can be switched off.

**Status: built and deployed 2026-12-09 in `voice-upgrade-20261209`; not yet used on a real signal.** See
[operations](../docs/operations/deemphasis.md) and the
[test record](../docs/testing/2026-12-09-deemphasis.md). Built out of order,
ahead of item 3, because it does not need recordings.

- It is a receiver setting on the Marine VHF and Marine Weather pages, **Off by
  default**, so the owner can compare by ear before it becomes the default.
- The stage is a 750-microsecond single pole with unity gain at 1 kHz. Measured
  +8.9 dB at 300 Hz and −9.3 dB at 3 kHz relative to 1 kHz; noise 5.7 dB lower
  for the same 1 kHz level on synthetic FM.
- Nobody has listened to it. The A/B comparison on a weather channel is owed.

## Item 5 — Two-stage decimation

**Why.** The channel filter does all of its work at the full 1.536 MHz rate.
Measured on the review workstation it is about 82% of the receiver's
processing time. On BOATPI5 the radio process averaged about 47% of
one core on the day of the review.

**What changes** ([dsp.py](../services/radio/sdr_radio/dsp.py)). Reduce the rate
in two steps, 1.536 MHz to 192 kHz with a short wide filter, then 192 kHz to
48 kHz with the sharp channel filter. The combined response matches today's
filter.

**Evidence.** From [verify_claims.py](evidence/verify_claims.py):

| Filter design | Filter time | Whole receiver | Rejection of signals that would fold onto the channel |
| --- | --- | --- | --- |
| Current single stage, 2,049 taps | baseline | baseline | not applicable |
| Two stages, 129-tap first stage | 3.3 times less | 2.35 times less | 93 dB or better |
| Two stages, 49-tap first stage | 5.4 times less | 3.0 times less | 81 dB or better |

Both two-stage versions match today's passband: −0.5 dB at 3 kHz, −1.6 dB at
3.4 kHz, −6 dB at 4 kHz and −26 dB at 5 kHz.

The review's first summary said "several-fold". That was overstated: the filter
alone becomes several times cheaper, but the rest of the receiver's work is
unchanged, so the whole process is expected to use between a half and a third of
today's CPU. This must be measured on BOATPI5.

**How it is tested.** The new filter's output is compared with the current one
on the same input; the passband must match within 0.1 dB and off-channel
rejection must stay at 80 dB or better. Then CPU use is measured on BOATPI5.

**Risk and rollback.** Low. Item 6 depends on it, because the first stage can
be shared by several channels.

## Item 6 — Several channels from one capture

**Why.** The dongle already captures 1,536 kHz at once and the receiver uses
8–16 kHz of it. Channels that sit within one capture can be demodulated
together without retuning. One dongle still cannot cover two different bands at
once, so the existing arbitration between bands stays as it is.

Groups that fit:

| Group | Span |
| --- | --- |
| DCA Departure 118.950, Tower 119.100, Approach 119.850 | 900 kHz |
| Marine CH 16 with nearby channels such as 6, 9, 13 and 22A | about 800 kHz |
| AIS 161.975 and 162.025 with all seven weather channels up to 162.550 | 575 kHz |

**What changes, in stages.**

1. Activity across every in-capture channel at once, so a scan inside one group
   needs no retuning and misses no call starts.
2. A priority watch: keep listening to one channel and switch to CH 16 when it
   becomes active.
3. Audio from more than one channel, selected or mixed.
4. Feed the AIS channels to a decoder while weather audio plays. The AIS decoder
   itself is separate roadmap work.

This needs the tuner centre to be chosen for the group rather than for one
carrier, a squelch per channel, and a clear display of which channel is being
heard.

**How it is tested.** Synthetic multi-carrier replays first, then the DCA group
with the owner listening. CPU use is checked at each stage.

**Risk and rollback.** This is the largest item and changes the receiver's
structure. Each stage is a separate release.

## Item 7 — Rolling log of gain and levels

**Why.** The receiver overwrites its status file twice a second and keeps no
history of gain, level or noise. The review had one afternoon's snapshot to work
from, and could not compare sessions because the antenna arrangement was not
recorded with the numbers.

**What changes** ([live.py](../services/radio/sdr_radio/live.py)). Every second
or two while receiving, append one line to a small rotating file in the radio
state directory: time, frequency, mode, gain, squelch, averaged channel level,
noise, above-noise, rail fraction and queue drops. Add an optional short owner
note for the antenna and filter arrangement. No audio and no IQ are stored.

**How it is tested.** File size stays bounded; a restart does not corrupt it;
the page can show the last hour.

**Risk and rollback.** Low. It is small enough to ship with any other item.

## Housekeeping

- Record the Flamingo+ FM v2 filter and the ferrite chokes in the runbooks, and
  run the with/without comparison at matched settings that the repository asks
  for. The handoff now records the owner's report that they are fitted.
- `RSP1B SDRplay/` is settled: tracked, except the SDRconnect archive, which is
  Git-ignored (owner decision, 2026-12-09).
- Wi-Fi on BOATPI5 read −74 dBm upstairs. If live audio stutters, improve that
  link before looking at the receiver.
- Rebuild the Python environment on this Mac so `make test` runs here.
- Stop the audio adapter reconnecting with a stale epoch after each command, and
  remove the leftover temporary file in the radio state directory.

## Decisions for the owner

1. Decided 2026-12-09: build items 1–4 one at a time and discuss 5–7 later.
   Items 1, 2 and 4 were deployed together on the owner's approval.
2. Decided 2026-12-12: short, explicit recordings of weak aircraft
   transmissions may be captured for item 3, kept in ignored local storage.
3. The default squelch once item 2 is in place.
4. Decided 2026-12-09: track `RSP1B SDRplay/` except the 159 MB SDRconnect
   archive, which is Git-ignored because it is larger than GitHub's 100 MB
   per-file limit.
5. Decided 2026-12-09: `AGENTS.md` is used in place of `CLAUDE.md`, and the
   Claude attribution form is now recorded there and in the parent's policy. The
   commit helper script remains Codex-specific.
6. Whether to install the internal CA root on this Mac. Gitea was reached for
   this review by pinning the server's public key, at the owner's instruction.
