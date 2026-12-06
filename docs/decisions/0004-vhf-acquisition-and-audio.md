# ADR 0004 — Live NFM acquisition and shared browser audio

- Date: 2026-12-06
- Status: Accepted for the first Marine VHF implementation; voice/coverage acceptance open
- Extends: [ADR 0003](0003-receiver-status-service.md)

The owner accepted Home's appearance/status and authorized Marine VHF next.
They report the supplied long telescopic elements, each extended approximately
3–4 feet, and a location about five miles from the water. These are owner
estimates, not antenna measurements or a confirmed coverage model.

Keep the existing pinned, bias-tee-off Blog driver and one open USB handle.
Use asynchronous bounded IQ acquisition at **1,536,000 complex samples/s**;
center the tuner 384 kHz above the selected carrier and translate digitally.
Stop/cancel the sample reader before changing settings, flush old buffers, then
start the new epoch without reopening USB. Driver errors clear identity; failed
reader shutdown terminates the service for scoped recovery. Return idle after
receiver recovery or API restart/heartbeat loss; never resume acquisition silently.

For this first NFM adapter, retain Python 3.14 and use NumPy 2.5.5/SciPy 1.18.1
native array/polyphase/filter implementations. This supersedes the proposed GNU
Radio/Python 3.13 choice **for this adapter only**. It reuses the verified direct
library binding and avoids introducing a second hardware source/library. The
768 ksample/s prototype was rejected by the actual driver; its valid-rate check
requires this higher rate. Replay verifies the matching decimation ratio.

A 1,025-tap channel filter decimates by 32 to 48 ksample/s, followed by the FM
phase discriminator, 250–3,400 Hz voice filtering and decimation to mono 24 kHz
16-bit PCM. Gain leveling is bounded and output is limited to ±0.9 full scale.
Squelch compares channel power density with nearby noise; zero opens the audio.
Spectrum, channel level and estimated signal above noise are relative digital
measurements, not calibrated RF power or proof of speech. Activity history has
a minimum 3 dB threshold even when squelch is disabled.
[Polyphase implementation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.upfirdn.html),
[NumPy package](https://pypi.org/project/numpy/2.5.5/),
[SciPy package](https://pypi.org/project/scipy/1.18.1/),
[pinned sample-rate validation](https://github.com/rtlsdrblog/rtl-sdr-blog/blob/67d4a4ed54e964be128a69c05bf95625a16c52d2/src/librtlsdr.c).

Add a mode-0660 Unix socket in a parent-provisioned root:10001 mode-2770 directory.
API and radio share this directory; radio gets supplementary group 10001 while
retaining its exact USB group/node. Radio still has **no network**, capabilities,
Docker socket or host credentials. API has no USB. The socket accepts bounded
JSON control or PCM subscription; it has no shell, package or host-control API.

The API enforces login, operator/admin role, Origin and CSRF. The receiver
independently validates frequency/settings, command age, boot ID and expected
revision. Controller identity binds the authenticated session and browser ID.
Another browser can listen; changing its task needs explicit Take control.
Any operator can explicitly Stop. Request IDs are deduplicated within a bounded
128-entry cache; transport timestamps do not change request identity. Successful
and rejected command outcomes are logged with bounded rotation. Status Refresh
and page navigation never tune. Starts are bounded to the visible selected
10-minute, 30-minute or one-hour duration (30 minutes by default).

The API connects once to PCM for each requested stream epoch and runs one FFmpeg
MP3 encoder, sharing output with at most four authenticated listeners. Native IQ,
PCM and client queues are bounded; slow audio consumers are disconnected without
stopping USB. A listener disconnect is not a hardware error. Epoch changes close
old streams and browsers reset their media element before showing/playing the
new epoch. Local volume/mute/Stop audio do not control acquisition. The synthetic
tone remains separately labeled. PCM/AudioWorklet is still a future alternative.

The dated U.S. channel pack preserves ship/shore receive choices, aliases, uses
and source qualifications. DSC and AIS are not voice choices. Disputed transition
and legacy entries are excluded from scanning. Direct tuning is restricted to
marine-band 25 kHz carriers, excluding DSC/AIS; other page adapters remain disabled.
A host-local, bounded weather comparison can test the common NFM path without
enabling the Weather page. No feed/export or transmit feature is added.
[USCG channel source](https://navcen.uscg.gov/us-vhf-channel-information).

Scan visits 2–32 selected carriers, holds on activity and resumes after the
configured hang time. Seek makes one pass and holds on its first detection.
Both are interruptible, time bounded and share the same sole receiver. Current-
passband spectrum and bounded activity history are available; full-band sweep
and Home reception survey remain separate unimplemented capabilities.

Actual ARM64 acquisition, browser stream clocks, retuning, exclusive-controller
checks, scan progression and idle recovery pass. Short live observations are not
intelligible-voice, continuous-watch, antenna/coverage, hotplug or power-loss
acceptance. See [operations](../operations/vhf.md) and
[validation](../testing/2026-12-06-vhf.md). Future AM/WFM/SSB or native decoders can
use another adapter after measurement; this decision does not replace them with
unvalidated Python implementations.

## Weather extension — 2026-12-06

The owner selected Marine Weather after the move upstairs. Release 0.4.0 enables
its page through this same NFM/MP3 adapter, with the seven verified NOAA carriers.
A bounded comparison explicitly interrupts listening, measures one second per
channel after settling, and tunes the highest measured signal above local noise.
It preserves controller/revision checks, cancellation and idle recovery; the
comparison table labels partial/interrupted results and settings/time. No new
service, host permission, driver or DSP dependency is introduced. The earlier
host-local diagnostic-only weather allowance is replaced by the public module.
See [Weather operations](../operations/weather.md).
