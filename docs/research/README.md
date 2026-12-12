# SDR research — 2026-12-06

The original five radio notes were researched before planning. The owner has
now requested the [implementation plan](../implementation-plan.md); the new
architecture note and scoped read-only host observation extend that checkpoint.
No application installation, driver change or RF test occurred during that
research checkpoint. The later [website foundation](../testing/2026-12-06-foundation.md)
is now deployed; later live VHF/Weather/Aircraft work is recorded in the
[current handoff](../handoff.md). Website requirements remain in the root README,
AGENTS and [picture/feature guide](../website-guide.md). Software support below
means upstream documentation/source evidence, not successful operation here.

| Research note | Coverage |
| --- | --- |
| [Drivers and receiver software](drivers-and-software.md) | Linux USB ownership, V3 sampling, Airspy/SDR# clarification, SDR++, browser alternatives, ARM64 and licensing |
| [Marine voice and weather](marine-vhf-and-weather.md) | CH 16, complete published USCG U.S. channel-table snapshot, ship/shore distinction, regional changes, seven NOAA frequencies, alerts |
| [Aircraft voice and broadcast radio](aircraft-and-broadcast.md) | Aircraft services and 25/8.33 kHz tuning, AM/FM grids and demodulation, RDS, nrsc5 HD Radio |
| [AIS and ADS-B](ais-and-adsb.md) | Decoder candidates, OpenCPN boundary, moving-boat GPS, target data and offline maps |
| [Weather satellites](weather-satellites.md) | NOAA retirement, Meteor M2-3/M2-4, LRPT/SatDump, capture and image provenance |
| [Web/container architecture](web-and-container-architecture.md) | Compose/Python/NGINX, ARM64 packaging, browser/audio and self-signed certificate evidence for the implementation plan |
| [Automated clock calibration](automated-clock-calibration.md) | Installed rtl_test PPM method, host-clock limits, read-only Pi findings, bounded diagnostic procedure and GSM/LTE alternatives |
| [NAVTEX and HF Weather Fax](navtex-and-weather-fax.md) | Added 2026-12-12: text envelopes, marine radiofax format, tuning distinctions, V3 MF/HF limits; no decoder/configuration selected |
| [Upstream snapshot](upstream-snapshot.json) | Repository commits, release metadata, selected ARM64 assets and license evidence retrieved this date |

The owner's “airplay” clarification means **Airspy / SDR# guidance**. For our
RTL-SDR Blog V3, the Linux receiver interface is `librtlsdr` and `libusb`;
Airspy and SDRplay hardware use different source modules. SDR++ is a useful
candidate, but its native GUI and remote-IQ server do not themselves supply the
requested thirteen-page HTTPS website. See the [driver findings](drivers-and-software.md)
for source evidence and the distinction between package availability and validation.

The first future marine reception goal explicitly includes **CH 16 at
156.800 MHz, NFM, with intelligible audio at the browser device**. A quiet
channel is inconclusive; weather broadcasts can provide continuous comparison
signals. Scanning away from CH 16 interrupts monitoring. The
[marine note](marine-vhf-and-weather.md) records the channel details and evidence
needed to distinguish tuning, reception and audible output.

The supplied AIS link was a duplicate weather-satellite link. The correct
historical article is [Cheap AIS Ship Tracking](https://www.rtl-sdr.com/rtl-sdr-tutorial-cheap-ais-ship-tracking/).
Current Linux candidates include AIS-catcher, readsb and SatDump. `nrsc5` is a
separate digital-broadcast decoder, not an ordinary FM audio setting. They are
proposed adapters in the implementation plan, not installed components;
see the individual notes for compatibility boundaries.

Two dated changes matter to boat use: the three remaining NOAA APT spacecraft
were decommissioned in 2025, and Canada's Weatheradio service ended in March
2026. Meteor LRPT and Canadian Coast Guard marine weather need their own current
profiles. Supporting primary sources are in the [satellite](weather-satellites.md)
and [weather](marine-vhf-and-weather.md) notes.

## How this research affects the thirteen pages

| Page | Concrete research implication |
| --- | --- |
| Home | Identify loaded driver, actual sampling mode, receiver owner and sample loss; “USB present” does not mean reception works |
| Marine VHF | CH 16 shortcut; named regional channel records with separate ship/shore carriers and digital exclusions |
| Marine Weather | Frequency-first NOAA labels; continuous audio; dated station availability; optional SAME handled separately |
| Aircraft Voice | AM; airport/service presets with source dates; translate 8.33 labels into actual RF frequencies |
| FM Radio | WFM; regional spacing/de-emphasis; optional stereo/RDS and a distinct HD decoder/program selector |
| AM Radio | kHz display and regional steps; V3 Q-branch direct sampling and suitable antenna; HD AM remains optional |
| HAM HF | Correct sampling across driver thresholds, USB/LSB and filters; HF remains in scope without buying a V4 |
| Sensor Sniffer | Preserve IQ and sampling metadata for repeatable investigation; this session does not replace the existing rtl_433 research |
| ADS-B | 1090 MHz decoder separate from voice; moving receiver position and boat-relative geometry are separate concerns |
| Marine AIS | Two adjacent AIS channels can share a capture; downstream OpenCPN export remains explicitly disabled |
| Weather Satellites | Current Meteor LRPT profiles, bounded IQ capture, decode progress, dated orbit data and image provenance |
| NAVTEX | Maritime text; station/subject/serial, incomplete/repeated messages; 490/518 kHz sensitivity needs proof |
| Weather Fax (HF) | Coastal radiofacsimile; assigned versus tuned frequency, line rate/IOC, image provenance and bounded replay |

## Evidence limits and unresolved inputs

U.S. channel plans are a research baseline, not a confirmed cruising-region
selection. The boat/bench location, local station choices, antenna/coax/filter/LNA
arrangement and loaded userspace library remain unverified. A subsequent
[read-only observation](../operations/2026-12-06-planning-observation.md) records
the RTL2838 descriptor, DVB binding and current permission limitation. The plan
now proposes audio, process and map approaches; the owner selects self-signed
browser bypass initially, with their existing CA later. GPS source, private
deployment values and consumer endpoints remain open.

Upstream branches and rolling releases can change. The JSON snapshot records
what was read; it is **not a dependency lockfile**. Exact binaries, image digests,
dependencies and permissions need later review. The source inspections found
documentation inconsistencies, recorded in the notes rather than silently
converted into configuration. Current satellite operation also requires recent
observations; catalog “active” flags alone are insufficient.

This work used public documentation, release metadata and limited source-file
inspection. Downloads are in ignored local research storage. No source code was
installed, built or executed. The original radio research did not use SSH.
The subsequent planning task used
read-only SSH, with no USB claims, scans, streams, navigation feed connections or
radio transmissions. Its current outcome and next milestone are in the
[handoff](../handoff.md); the earlier instruction to defer planning is superseded.
