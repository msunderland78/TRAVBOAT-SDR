# Receiver rules for agents

These standing requirements supplement [AGENTS.md](../AGENTS.md). Read this
file before changing receiver behavior, DSP, voice controls, calibration,
recordings, receiver tests or deployment. Read the linked operations, ADRs and
validation records for the affected feature. The root instructions retain the
operating restrictions and all thirteen page obligations.

This file holds implementation detail, not permission to operate BOATPI5.
Reception, measurements, scans, `rtl_test`, soaks, deployments and reboots still
require the owner's request. Keep release history and observations in the
[handoff](handoff.md) and [test records](testing/README.md).

## Recording, gain, squelch and de-emphasis

Recording (item 3, first step) saves channel samples for offline audio
comparison. Preserve these rules:

- Explicit only. The 30-second look-back lives in memory and is cleared on every
  retune, Apply, Stop and timer expiry; nothing reaches storage without the
  `record` command.
- Passive. Recording never retunes, restarts the device, changes a setting,
  flushes audio, transfers control or extends the listening timer.
- Aircraft Voice on one frequency only; refused during scans and gain
  measurements.
- Every event that ends or changes reception ends the recording and keeps what
  was captured, labelled as ended early.
- Bounded: 60 seconds after the request, 512 MB in total, 1 GB left free.
- Recordings are private runtime data under the radio state directory. Never
  commit or upload them. Collect or remove them from BOATPI5 only when the owner
  asks.
- `NFM.audio_from_channel` is the live audio path and the replay path. A change
  to it changes what is heard; item 3 variants are compared offline on
  recordings first and deployed only when the owner chooses one.

Read [recording operations](operations/recording.md),
[ADR 0008](decisions/0008-channel-recordings.md) and the
[test record](testing/2026-12-12-recording.md).

Item 1 adds a converter readout (headroom, rail hits, OK / close / clipping,
two-second averages) and a bounded **gain measurement** to the three voice
pages. Preserve these rules:

- The measurement is explicit, runs only during single-frequency listening
  under the existing controller/revision/age checks, and never extends the
  listening timer. Stop, any new task, timer expiry and recovery end it.
- It never changes the operator's gain setting. Step gains go to the tuner only;
  the stored setting is what every exit path returns to. Settings sent with the
  request are ignored.
- Audio is not delivered while it runs and the page says so.
- The result is a suggestion. A draft only fills the RF gain selector; **Apply
  receiver settings** remains the only way to change gain. Steps with any rail
  hit are never suggested. Without a steady signal the result is labelled
  *noise floor only*.
- Averages, holds and the converter state are computed in the receiver so every
  browser shows the same thing. The chart and table are display only.

Read [gain operations](operations/gain.md),
[ADR 0007](decisions/0007-converter-headroom-and-gain-measurement.md) and the
[test record](testing/2026-12-09-gain-measurement.md). Run `make test` and
`make test-gain` when changing this behavior.

Item 2 replaces the squelch detector (`dsp.Squelch`). Preserve these rules:

- The channel reading and its noise reference come from the same whole block,
  so broadband bursts cancel. Do not smooth them separately.
- The gate opens at the setting, closes 1.5 dB below it and stays open 0.4 s
  after the reading drops. 0 is always open. Squelch stays a draft until Apply.
- Blocks taken during the retune settle reset the gate; a tuning transient must
  not hold a scan. Scan and seek hold on the gate, and the activity history
  uses the smoothed reading.

Read [squelch operations](operations/squelch.md) and the
[test record](testing/2026-12-09-squelch.md).

Item 4 adds FM de-emphasis as an NFM-only receiver setting. Keep it **Off by
default** until the owner explicitly chooses otherwise. The owner has reported
favorable weather listening; that is not approval to change the default. It is a
draft until Apply, is never applied to Aircraft AM, and with the setting Off the
audio path must stay as it was. Read [de-emphasis operations](operations/deemphasis.md)
and the [test record](testing/2026-12-09-deemphasis.md).

## Voice pages, calibration and receiver ownership

The website foundation now runs on BOATPI5. Read the current
[operations runbook](operations/foundation.md) and
[validation record](testing/2026-12-06-foundation.md) before changing it.
Thirteen routes exist in source; eleven remain deployed. NAVTEX and Weather Fax
are disabled placeholders, with radio setup deferred. Login, presets/preferences
and synthetic audio remain available.
The owner approved Home and authorized **Marine VHF**, then **Marine Weather**
after moving the Pi upstairs. Both are deployed for testing. Weather uses the
same NFM/MP3 path, seven NOAA carriers, presets, scan/seek and a bounded channel
comparison; SAME/alerts remain disabled. Read [Weather operations](operations/weather.md)
and [validation](testing/2026-12-06-weather.md). Preserve explicit tuning,
interruption labeling and duration/idle-recovery limits.
The owner next authorized **Aircraft Voice**, with five DCA/Potomac examples and
an approximately three-mile-west-of-DCA listening location. Release 0.5.0 adds
AM through the shared receiver, U.S. 25 kHz direct/step selection, personal
presets, scan/seek/stop and browser audio. Preserve confirmed AM/NFM labels and
flush filters/audio epochs on mode changes. The controls below arrived with
`calibration-20261206`, API/radio 0.6.0; the current release is
`recording-20261212`, API/radio 0.10.0. AM is fixed at 8 kHz total RF
bandwidth (2,049-tap FIR, ±4 kHz nominal edges); retain NFM filtering. Show
applied bandwidth, hardware AGC configuration and PPM readback. RTL digital
AGC is explicitly off; numeric RF gain disables tuner AGC. New Aircraft starts
use manual 28 dB when supported; retain active settings. PPM is clock calibration,
not per-channel fine tuning; reject a readback mismatch. Separate audio leveling
remains enabled. DNR/noise blanking are future work, not installed plugins. Squelch is a
draft until Apply. Explicit **Take control & apply settings** preserves the
confirmed carrier and timer; show the applied value and pending changes. Do not
leave users with an unexplained disabled Apply after diagnostic sessions.
The three voice pages now have a browser-only two-minute FFT snapshot waterfall.
Preserve frequency/epoch isolation, duplicate suppression, real timestamp gaps,
stale/history labels, bounded memory and local-only Pause/Clear/zoom/color
controls. No waterfall interaction may tune RF or alter audio. Shared zoom now
reaches ±1 kHz with true 23.4375 Hz fine FFT bins (±24 kHz
coverage, approximately 0.8-second power average); wider views use the coarse
overview. Snapshot delivery remains about 1 Hz, not a continuous recording.
Weather-only marker-to-PPM draft requires explicit Apply; peak finding is not
proof of a reference carrier. Preserve serial-bound, atomic software calibration
persistence across voice pages/restarts, no EEPROM writes, readback validation
and visible fallback/save errors. Never copy the reference photos’ 27 ppm.
Read [calibration operations](operations/calibration.md) and
[ADR 0006](decisions/0006-fine-spectrum-and-calibration.md). Run
`make test-waterfall` for the offline three-engine
history/rendering checks when changing this behavior.
Read [automated clock research](research/automated-clock-calibration.md)
before using `rtl_test -p`: it is a host-clock-relative counter-pattern test,
requires exclusive USB ownership, and does not justify automatic correction.
Its presence/help/linkage are verified; a device-owning benchmark has not run.
8.33 kHz channel designators and
ADS-B remain disabled. Read [Aircraft operations](operations/aircraft.md),
[validation](testing/2026-12-06-aircraft.md) and
[ADR 0005](decisions/0005-aircraft-am.md). Weather speech and working
aircraft listening are owner-confirmed. CH 16 voice and broader coverage/browser
acceptance remain open.
Read [VHF operations](operations/vhf.md),
[validation](testing/2026-12-06-vhf.md) and
[ADR 0004](decisions/0004-vhf-acquisition-and-audio.md). The third container
owns the selected dongle, bounded NFM acquisition, task arbitration and live FFT/
audio. Home remains live; Refresh/page navigation never open or retune USB.
CH 16/CH 9 tuning, U.S. channel choices, scan/seek/stop and shared MP3 work in
browser-engine checks. The owner confirms hearing live CH 16 hiss with squelch 0 after reloading the
previous browser shell. Intelligible received voice is not yet confirmed.
Full-band sweep, Home survey, other modules, GPS and exports remain disabled.
