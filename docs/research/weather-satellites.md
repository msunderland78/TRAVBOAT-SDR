# Weather-satellite reception and image decoding

Research date: 2026-12-06. This research identifies current candidates and
technical requirements; no pass prediction, scheduled task, capture or decode
was started. A satellite catalog entry is not a live RF measurement.

## The supplied NOAA tutorial is now historical

The [RTL-SDR NOAA image tutorial](https://www.rtl-sdr.com/rtl-sdr-tutorial-receiving-noaa-weather-satellite-images/)
now warns that NOAA 15/18/19 have been decommissioned and points toward SatDump
for newer workflows. Its older Windows audio-routing/WXtoImg instructions remain
background for archived APT recordings, not a viable new live reception target.

NOAA's updated notice gives actual decommissioning dates:

| Satellite | Actual date in NOAA's updated record |
| --- | --- |
| NOAA-18 | June 6, 2025 |
| NOAA-19 | August 13, 2025 |
| NOAA-15 | August 19, 2025 |

Use the actual dates, not earlier planned dates in superseded notices.
[NOAA suspension/decommissioning notice](https://www.nesdis.noaa.gov/news/suspension-of-poes-data-users-after-june-16-2025-and-decommissioning),
[NOAA retirement account](https://www.nesdis.noaa.gov/news/legacy-orbit-noaa-decommissions-the-poes-satellite-constellation).
This finding concerns those legacy APT spacecraft, not the end of all NOAA
satellite weather services.

## Meteor M2-3 and M2-4

| Target | NORAD catalog ID | Documented low-band candidates | Evidence limit |
| --- | --- | --- | --- |
| Meteor-M N2-3 / M2-3 | 57166 | LRPT around 137.900 or 137.100 MHz; 72k/80k profiles | SatNOGS marks satellite operational but reception status unknown |
| Meteor-M N2-4 / M2-4 | 59051 | LRPT around 137.900 or 137.100 MHz; 72k/80k profiles | Same distinction; listed transmitter alternatives are not simultaneous live confirmation |

[SatNOGS M2-3](https://db.satnogs.org/satellite/57166/),
[SatNOGS M2-4](https://db.satnogs.org/satellite/59051/).
The catalog contains several historical/alternative transmitter records, including
137.9125 MHz “IQ recording usage” entries. Do not treat every listed number as
a current physical center frequency or assume both spacecraft use identical
settings. This session did not obtain operator-confirmed current LRPT schedules
or verify an individual recent pass. Check recent observations before future use.

The reviewed SatDump pipeline explicitly offers **METEOR M2-x LRPT 72k** and
**80k**, uses OQPSK, lists 137.9 MHz as primary and 137.1 MHz as backup, and
includes M2-3/M2-4 satellite identification choices. The numbers are symbol-rate
profiles (72,000/80,000 symbols/s); do not confuse them with audio sample rate,
IQ sample rate or a casually labeled “kbps” catalog entry. The source's default
IQ sample-rate parameter is 1 million samples/s; it is not the signal's RF width.
[Pinned Meteor pipeline](https://github.com/SatDump/SatDump/blob/9fee0793c7d42bea2d401d330422e18c33c126fa/resources/pipelines/Meteor-M.json).

LRPT is a digital image-data path. It needs compatible IQ sampling, carrier/
symbol synchronization, error correction and instrument-image reconstruction;
ordinary FM speaker audio is not the equivalent of NOAA APT audio. Selecting
137.9 MHz alone does not establish a decode. The website should separate
detected energy, demodulator lock, valid frames, decoded product and displayed
image rather than presenting them as one success state.

## SatDump as a candidate

[SatDump](https://github.com/SatDump/SatDump) supplies a native interface and CLI
for live reception and file processing across many satellite pipelines. The
release listing includes stable 1.2.2 and rolling nightly, with Linux ARM64
artifacts including `satdump_1.2.2_arm64.deb` and
`satdump_rpi64_latest_arm64.deb`. A Raspberry Pi package is not proof of Ubuntu
26.04 dependency compatibility. The reviewed source commit is newer than the
stable release and must not be assumed identical to that binary.
[README](https://github.com/SatDump/SatDump/blob/9fee0793c7d42bea2d401d330422e18c33c126fa/README.md),
[release assets](https://github.com/SatDump/SatDump/releases),
[snapshot](upstream-snapshot.json).

The CLI is relevant to backend-owned capture/decode jobs on a server. It does
not itself provide the custom website's job lifecycle, permissions, arbitration,
progress transport or gallery. GPL-3.0 repository metadata is recorded; bundled
libraries and map/data resources still need review. No package or container
digest has been selected and no performance measurement exists on this Pi.

## Reception and processing constraints for the page

The 137 MHz antenna needs useful sky coverage over a pass; a terrestrial antenna
optimized near the horizon is not automatically ideal. V-dipole, turnstile and
QFH designs appear in the [Meteor reception literature](https://satellites.ham-amplifiers.com/meteor-m),
but the actual boat antenna, mounting, roll/pitch effects, cable loss, filters and
any LNA remain unknown. No antenna purchase or physical modification is selected.
Leave the V3 bias tee off until its connected equipment is known.

These polar-orbiting targets are only visible during passes. Position, UTC clock
and dated orbital elements matter; boat motion must be included in any eventual
pass prediction. Doppler shifts the received carrier during a pass. Stale
elements or an obstructed low-elevation pass can produce a miss even with working
software. A calendar prediction is not a guarantee the downlink is enabled.
Satellite reception must reserve the dongle explicitly and disclose interruption
of voice/weather/AIS. Scheduling remains an optional feature, not an enabled job.

The existing page's capture → decode → inspect/save workflow needs the following
evidence, independent of the eventual framework:

| Artifact / state | Information to preserve |
| --- | --- |
| Capture | Satellite/catalog ID, UTC start/end, boat position and validity, center frequency, sample rate/format, gain/PPM, antenna notes and sample-loss status |
| Demodulation | Pipeline and rate, lock/error information when exposed, settings and processing software revision |
| Decoded image | Instrument/channel selection, pass/time, partial/missing-data indication, product type and source capture |
| Derived image | Color combination, enhancement, map/projection/overlay parameters; distinguish generated composites from original channels |
| Gallery/download | Thumbnail, fit/zoom/pan, source/provenance, file format/size, retention state and explicit selected download |
| Failure | No signal versus wrong profile, no frame sync, incomplete frames, processing error, storage limit or receiver interruption |

Keep the original capture separate from derived products so another decoder
profile can be tried later. The pipeline contains optional missing-line filling;
filled/enhanced imagery must be labeled rather than treated as additional
observed pixels. A partial image can still be a valid partial result.
[Meteor product settings](https://github.com/SatDump/SatDump/blob/9fee0793c7d42bea2d401d330422e18c33c126fa/resources/pipelines/Meteor-M.json).

Storage is significant: at 1 million complex samples/s, 8-bit I plus 8-bit Q
is 2 MB/s, or 1.8 GB in fifteen minutes; float32 I/Q is four times larger.
These are arithmetic examples, not captured sizes or tested settings. Bounded
duration/retention, free-space accounting and cancelable processing belong in
the requirements. CPU, temperature and interference with existing services
remain unmeasured, even with 16 GB RAM.

Cached orbit data and installed decoders can support onboard processing without
WAN, with element age visible. Downloaded internet imagery is a different data
source from RF-derived images. Higher-frequency HRPT/GOES and other missions
have different antennas, bandwidth and decoder requirements; the V3's ability
to tune a frequency alone is insufficient evidence of feasibility. They are not
substitutes for the requested Meteor research or silently added deployments.
