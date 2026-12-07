# Aircraft voice, FM, AM and HD Radio

Research date: 2026-12-06. These are receiver capabilities and tuning facts,
not a selected runtime or locally verified station list. Keep Aircraft Voice,
FM Radio and AM Radio as separate website destinations and saved-state groups.

## Aircraft voice

The U.S. civil VHF communication grid covers **118.000–136.975 MHz in 25 kHz
steps**: 760 possible carrier positions, `118.000 + 0.025 × n MHz`, with
`n = 0…759`. Voice uses AM, not marine NFM or broadcast WFM. The full grid is
not a list of local active voice assignments; some frequencies support data.
[FAA AC 90-50D](https://www.faa.gov/airports/resources/advisory_circulars/index.cfm/go/document.information/documentNumber/90-50D),
[aeronautical frequency uses, 47 CFR 87.173](https://www.govinfo.gov/content/pkg/CFR-2024-title47-vol5/xhtml/CFR-2024-title47-vol5-part87.html).

| Service / useful preset category | What the user can hear | How to identify the carrier |
| --- | --- | --- |
| ATIS | Repeating airport information | Current airport Chart Supplement entry; not one nationwide channel |
| AWOS / ASOS | Automated weather where a VHF voice outlet exists | Published facility frequency; not every station has the same outlet |
| Tower | Runway/airport control | Airport and runway/sector assignment |
| Ground / clearance delivery | Surface movement and clearances | Separate published frequencies where provided |
| Approach / departure | Terminal-area traffic | Published sector/facility; multiple frequencies possible |
| ARTCC / center | En-route traffic | Regional sector and altitude coverage |
| CTAF / UNICOM | Local traffic/advisories at relevant airports | Published airport CTAF; do not assume all use 122.800 |
| MULTICOM | Self-announced traffic where specified without tower/FSS/UNICOM | 122.900 MHz in the FAA-described U.S. case |
| Civil emergency / guard | Emergency traffic when present | 121.500 MHz; quiet is normal |
| Military emergency | Separate UHF reception possibility | 243.000 MHz; not part of the civil VHF scan grid |

[FAA AIM services and CTAF guidance](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap4_section_1.html),
[FAA emergency frequencies](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap6_section_3.html).

The [FAA Digital Chart Supplement](https://www.faa.gov/air_traffic/flight_info/aeronav/digital_products/dafd/)
is issued every 56 days and supplies airport communications information. Record
airport/facility, service, carrier, region, source and effective dates with each
preset. No Traverse City or other airport frequency was guessed from the boat
project name or the reference pictures. A current local list depends on the
owner's reception area. Cache approved data for offline listening.

European 8.33 kHz channel designators require a separate mapping. For example:

| Selected channel label | Actual RF carrier MHz | Channel-spacing profile |
| --- | --- | --- |
| 118.000 | 118.000000… | 25 kHz |
| 118.005 | 118.000000… | 8.33 kHz |
| 118.010 | 118.008333… | 8.33 kHz |
| 118.015 | 118.016666… | 8.33 kHz |

These examples come from the published
[AirNav Ireland AIP frequency/channel table](https://www.airnav.ie/AIRAC_SEPT_2026/2026-09-03-AIRAC/html/eAIP/EI-ENR-1.8-en-IE.html).
The dated AIP is evidence for the mapping, not a current worldwide airport list.
Store label and carrier separately; repeatedly adding a rounded 8,330 Hz step
would drift from the exact grid. A channel label alone also does not select the
correct AM filter width. Guard and other retained 25 kHz channels need explicit
records in a mixed plan.

Receiver implications: AM demodulation, adjustable voice filter, RF/audio gain
distinction, squelch, short-transmission-aware scan hold/resume, favorites and
confirmed tuning. Around 8–12 kHz total AM filter width is an exploratory range
for ordinary 25 kHz voice channels, not a universal or tested setting; narrower
spacing needs a suitable narrower filter. Aircraft can be audible when the
ground station is not because of antenna height/terrain. A one-sided conversation
is not automatically a decoder fault. ADS-B data at 1090 MHz is a different task.

### Aircraft noise controls

Owner-requested refinement, 2026-12-06: use an 8 kHz total AM channel filter,
check PPM calibration and disable hardware AGC for a manual-gain listening trial.
RF channel width, audio voice bandwidth and 25 kHz channel spacing are distinct.
An IQ low-pass cutoff of 4 kHz corresponds to −4…+4 kHz, 8 kHz total;
[RTLSDR-Airband bandwidth guidance](https://github.com/rtl-airband/RTLSDR-Airband/wiki/Limiting-channel-bandwidth)
uses this same total-width convention. Our code uses its own FIR/envelope DSP,
not that package. Current implementation details are in [ADR 0005](../decisions/0005-aircraft-am.md).

The pinned [RTL-SDR Blog API header](https://github.com/rtlsdrblog/rtl-sdr-blog/blob/67d4a4ed54e964be128a69c05bf95625a16c52d2/include/rtl-sdr.h)
defines separate RTL digital AGC and tuner automatic/manual gain calls; manual
mode is required for numeric tuner gain. It also defines PPM setter/getter.
PPM is oscillator calibration, not a per-channel Hz control. A successful setter
and matching getter establish configuration, not externally measured RF accuracy.
There is no blanket guarantee that all AGC worsens every aircraft signal. Manual
gain offers a repeatable comparison; receiver dynamic range, local interference
and the desired signal matter. Preserve audio gain/leveling as a separate concept.

DNR reduces background noise; a noise blanker removes short high-energy impulses.
See [SDR Console receive DSP](https://www.sdr-radio.com/receive-dsp) and
[wideband DSP](https://www.sdr-radio.com/wideband-dsp). These are examples of
features in other applications, not installed plugins in this website. Our
current software has neither. Proposed DNR needs an Off setting, conservative
adjustable strength, latency/CPU bounds, and equal-level comparisons using the
same weak/strong recorded speech and silence. Check lost consonants, pumping,
musical artifacts and intelligibility rather than equating quieter output with
better reception. DNR cannot be assumed to recover speech absent from the RF
capture or undo clipping. Do not select a dependency or claim speech preservation
before testing it on the Pi and actual aircraft audio.

## Broadcast FM

The standard U.S. broadcast band is 88–108 MHz, with carriers **88.1–107.9 MHz
at 200 kHz intervals**, channels 201–300. All standard carriers are described
by `88.1 + 0.2 × n MHz`, `n = 0…99`; a U.S. seek should use that grid instead
of stopping at every arbitrary ruler position. Other regions use different
spacing/ranges, so manual tuning and regional seek profiles should be separate.
[47 CFR 73.201](https://www.law.cornell.edu/cfr/text/47/73.201).

Use **wideband FM**. U.S. 100% modulation corresponds to ±75 kHz deviation;
this is not a 75 kHz channel width. Roughly 150–200 kHz RF filtering is an
exploratory broadcast-reception range; stereo/data and strong adjacent stations
affect the useful setting. Do not reuse a marine voice filter.
[FCC technical definitions](https://www.law.cornell.edu/cfr/text/47/73.310).

Stereo decoding uses a 19 kHz pilot and a 38 kHz difference subcarrier; a strong
carrier alone does not prove stereo lock. A mono fallback can remain usable
when stereo is noisy. Receiver de-emphasis must match the region (the usual
U.S. broadcast setting is 75 µs); its exact backend setting remains to be
verified. Preserve regional de-emphasis as a configuration field, not a global
audio effect applied to marine voice or digital IQ.
[Stereo standard](https://www.law.cornell.edu/cfr/text/47/73.322),
[FCC FM transmission requirements](https://www.law.cornell.edu/cfr/text/47/73.317).

RDS/RBDS data accompanies analog FM around the 57 kHz subcarrier. It can support
station identification and text, but metadata is optional, sometimes delayed,
and should not overwrite a user's preset name without a clear policy. RDS is
not HD Radio, and a song label may be absent even when analog audio is excellent.
[RDS Forum technical description](https://www.rds.org.uk/2010/pdf/RDS%20eBook%202018_9782940536191.pdf).

The existing page requirements still apply: direct/ruler/step tuning, six visible
preset slots, named persistent stations, scan/seek/stop, signal/spectrum/history
and client audio. A saved station should keep frequency, region, desired analog
or digital service and optional program ID. Display a confirmed tune before
claiming playback; signal quality, stereo lock, RDS text and HD lock are separate.
Local reception and decoding must work without an internet station directory.

## Broadcast AM and the V3

The U.S. AM band spans 535–1705 kHz; assigned broadcast carriers are
**540–1700 kHz in 10 kHz steps**, 117 positions:
`540 + 10 × n kHz`, `n = 0…116`. This includes the expanded 1610–1700 kHz band.
Band edges are not station centers. The common “530 AM” receiver extension
must not silently be represented as a standard 540–1700 broadcast assignment.
[47 CFR 73.14](https://www.law.cornell.edu/cfr/text/47/73.14).

Provide an explicitly separate regional 9 kHz grid when required, rather than
changing only the label from MHz to kHz. AM seeks must use the selected region;
station lists need source/effective dates. The owner has not selected a cruising
region beyond this U.S. research baseline. The FCC
[AM query](https://www.fcc.gov/media/radio/am-query) and
[FM query](https://www.fcc.gov/media/radio/fm-query) are station-lookup entry
points; direct retrieval failed here, so no station results were imported.

Medium-wave AM requires the V3's HF sampling path, usually Q direct sampling,
and an appropriate antenna. A short VHF antenna cannot be assumed suitable.
The manufacturer notes attenuation below 2 MHz in some V3 batches and alias
images in direct sampling. See the [driver note](drivers-and-software.md) for
the current 24 MHz source threshold versus the guide's 28.8 MHz statement.
[V3 guide](https://www.rtl-sdr.com/rtl-sdr-blog-v-3-dongles-user-guide/).

AM envelope demodulation is a basic candidate; synchronous AM would be a
separately verified improvement, not an assumed feature. Filter width trades
fidelity against adjacent-station interference: an exploratory 6–10 kHz total
RF passband passes roughly 3–5 kHz of double-sideband audio. Preserve adjustment,
audio AGC and weak-signal behavior. Day/night propagation and electrical noise
can change reception; do not turn a past station scan into a current availability
claim. Unknown local interference/antenna conditions remain unmeasured.

For HAM HF, the same sampling/antenna issues apply, but intelligible SSB needs
USB/LSB selection, appropriate bandwidth and fine frequency control. This note
does not replace that page with VHF/UHF ham presets or require a V4 purchase.

## HD Radio with nrsc5

The reviewed `theori-io/nrsc5` supports RTL-SDR or IQ files, command-line use and
C/Python APIs. Release v3.2.0 is listed; current source is separately recorded.
The README includes Ubuntu/Debian/Raspbian builds, optional ARM NEON, and
FFTW/libusb-via-librtlsdr/audio-codec dependencies. It also documents **AM
digital reception (`--am`)**, so “FM only” would be inaccurate for this snapshot.
That does not prove any local AM HD station or V3 AM decode.
[Pinned README](https://github.com/theori-io/nrsc5/blob/33f891201616a7c2d85a51c1beef651d475b5381/README.md).

This decoder needs the broadcast's digital RF information, not speaker audio
from ordinary WFM. The pinned API declares unsigned 8-bit complex IQ input at
1,488,375 samples/s, native FM input at 744,187.5 samples/s and native AM input
at 46,511.71875 samples/s for the specified signed/float formats. Those rates
are **format-specific**; arbitrary SDR recordings need compatible conversion.
Decoded audio is 44.1 kHz. API events expose sync/lost-sync, BER/MER, audio,
station/service/program information and received data objects.
[API definitions](https://github.com/theori-io/nrsc5/blob/33f891201616a7c2d85a51c1beef651d475b5381/include/nrsc5.h).

The website could expose analog/HD choice, discovered programs, selected service,
lock/buffering state, available station/song text and client audio. A station
frequency is not enough to identify an HD subchannel; persist the decoder's
program identifier as well. Discover available programs instead of hardcoding
every station to four: the README's positional help and its runtime key range
differ. Program availability and metadata come from the received service.
[CLI/API usage](https://github.com/theori-io/nrsc5/blob/33f891201616a7c2d85a51c1beef651d475b5381/README.md).

Analog/HD switching, any automatic fallback and audio delay alignment remain
design questions. nrsc5 alone does not provide the requested browser player or
one-dongle arbitration. Loss of digital lock must not leave a misleading
“playing” indicator. Receive-side filenames/text/images are untrusted data;
the upstream README itself flags unrestricted AAS file dumping as insecure.
Any future artifact handling needs bounded storage and safe naming/rendering.

Its LICENSE explicitly says GPL-3.0-or-later even though GitHub's API metadata
reports `NOASSERTION`; dependency/license review still applies, including the
audio codec library. No ARM64 build or decode was run.
[Pinned license](https://github.com/theori-io/nrsc5/blob/33f891201616a7c2d85a51c1beef651d475b5381/LICENSE).
