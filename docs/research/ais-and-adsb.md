# AIS, ADS-B and moving-boat displays

Research date: 2026-12-06. Decoder capabilities below are documented upstream;
none has been installed or tested here. BOATPI5's OpenCPN bench is unchanged,
navigation work remains paused and all SDR/shared marine exports remain disabled.

## AIS: radio and decoded information

The owner supplied the NOAA satellite tutorial as the AIS link by mistake. The
relevant historical RTL-SDR article is
[Cheap AIS Ship Tracking](https://www.rtl-sdr.com/rtl-sdr-tutorial-cheap-ais-ship-tracking/).
It illustrates the antenna → receiver → decoder → map path, including OpenCPN,
but its Windows virtual-audio and older decoder recipes are not our Linux
installation instructions. Its illustrative range must not become a promised
coverage radius for a moving boat.

AIS 1 is **161.975 MHz** and AIS 2 is **162.025 MHz**, conventionally 87B/88B
or 2087/2088. AIS uses 9,600 bit/s GMSK; it is data, not marine voice. A central
capture around 162.000 MHz can include both channels because their centers are
only 50 kHz apart, provided the decoder/sample chain preserves the required
passbands. This does not imply simultaneous reception of CH 16 at 156.800 MHz.
[USCG channel table](https://navcen.uscg.gov/us-vhf-channel-information),
[USCG AIS description](https://www.navcen.uscg.gov/how-ais-works?pageName=GMDSS).

Useful fields include MMSI, vessel name/type, position, speed over ground,
course over ground, heading when transmitted, navigation status, dimensions,
destination and ETA when available. Dynamic and static reports arrive at
different times; a position without a name is legitimate. Invalid/not-available
values must remain missing, not become zero speed, north heading or coordinates
at 0°,0°. Keep per-field/message age and source, rather than one “fresh vessel”
timestamp masking old static data. AIS can also describe aids to navigation and
base stations; not every valid target is a ship.
[USCG AIS FAQ](https://www.navcen.uscg.gov/ais-frequently-asked-questions),
[AIS report fields](https://navcen.uscg.gov/ais-class-a-reports).

## AIS-catcher as a candidate

[AIS-catcher](https://github.com/jvde-github/AIS-catcher) supports RTL-SDR and
provides decoding, a web viewer and outputs usable by other applications. Current
release metadata lists v0.71; v0.70 supplies several ARM64 Debian/Ubuntu assets.
The project documents Raspberry Pi/Linux and Docker paths. That is upstream
support evidence; neither an existing ARM64 binary nor a mutable container tag
proves compatibility with BOATPI5's selected userspace.
[Linux installation](https://jvde-github.github.io/AIS-catcher-docs/installation/ubuntu-debian/),
[Docker documentation](https://jvde-github.github.io/AIS-catcher-docs/installation/docker/),
[snapshot](upstream-snapshot.json).

Its current documentation offers NMEA outputs over UDP/TCP and structured data
through APIs. It documents GPS-fed station position using NMEA GGA/RMC/GLL or
gpsd, relevant to a moving boat. Neither feature selects our shared GPS producer
or creates an integration agreement. The decoder's own web viewer may be useful
for comparison; incorporating it into our styled page is an unresolved choice.
[Chart-plotter output](https://jvde-github.github.io/AIS-catcher-docs/managed/chart-plotter/),
[GPS location](https://jvde-github.github.io/AIS-catcher-docs/advanced/GPS/),
[API reference](https://jvde-github.github.io/AIS-catcher-docs/).

The Docker examples pass broad USB access and sometimes host networking. They
are not approved deployment settings for this shared Pi. Device scoping, image
architecture/digest, backend bindings, hotplug, retained data and library versions
remain to be chosen. Public community feeds are optional and are not part of the
owner's current request. In particular, the Linux guide warns that switching
to manual mode can create a default configuration with sharing enabled when
none exists. That behavior needs explicit review before adopting its installer.
No feed/account was enabled.

## OpenCPN and other marine consumers

AIS-catcher documents NMEA over UDP into OpenCPN's Network/NMEA 0183 connection;
10110 is its conventional example port. This is useful interoperability evidence,
**not an allocated BOATPI5 endpoint**. On this host the applications are in
separate containers: `127.0.0.1` inside one container is not automatically the
other application, even when both run on BOATPI5. The parent's network and
navigation boundaries govern any eventual connection.
[AIS-catcher OpenCPN example](https://jvde-github.github.io/AIS-catcher-docs/managed/chart-plotter/),
[project integration contract](../integration.md).

Future compatibility needs complete, checksummed NMEA AIS sentences, including
multipart `!AIVDM` messages where applicable. Preserve source and receive time
outside the sentence if the transport cannot carry them. A successful UDP send
only establishes local sending, not receipt, parsing or visible targets in
OpenCPN. Export connection health must remain separate from RF/decoder health.

The required backup role raises unresolved integration questions: source
priority versus the dedicated transceiver, matching/duplicate suppression,
own-vessel treatment, stale targets, output loops and whether backup selection
is manual or automatic. The Digital Yacht owner label **AIS-6000**, likely
**AIT6000**, is still unconfirmed. Nothing here changes or controls that separate
transceiver. An SDR retuned to entertainment is unavailable as continuous AIS
backup; show that state on the page and to any agreed downstream consumer.

## ADS-B: 1090 MHz aircraft reception

The supplied [RTL-SDR ADS-B article](https://www.rtl-sdr.com/adsb-aircraft-radar-with-rtl-sdr/)
is a useful historical introduction. Its rtl1090/ADSB#/Virtual Radar examples
do not establish a current Linux backend. A suitable 1090 MHz antenna and
line-of-sight reception remain physical prerequisites; marine-VHF antenna
performance cannot be assumed at this much higher frequency.

1090 MHz extended squitter and U.S. **978 MHz UAT** are different ADS-B links.
Receiving 1090 does not receive every 978-equipped aircraft. A UAT decoder and
appropriate sampling are separate capabilities; the single V3 cannot capture
both widely separated links continuously at once. Aircraft voice AM is also a
separate task. No traffic-service completeness is claimed.
[FAA ADS-B resources](https://www.faa.gov/air_traffic/technology/equipadsb/resources).

`wiedehopf/readsb` is a current Mode S/ADS-B candidate with RTL-SDR support,
JSON outputs and Beast/SBS/network formats. Its Makefile recognizes ARM/aarch64;
its README documents Debian/Ubuntu builds. The README also contains older Pi
compiler examples; those flags are not an ARM64 Pi 5 recipe. The project has no
release entries in the queried release list, so the research records a commit
rather than inventing a release version.
[README](https://github.com/wiedehopf/readsb/blob/5a43f40744ebbaf7f79f7ce9878f614a45609270/README.md),
[Makefile](https://github.com/wiedehopf/readsb/blob/5a43f40744ebbaf7f79f7ce9878f614a45609270/Makefile).

Its output schema distinguishes message age, position age, barometric versus
geometric altitude, callsign, ground speed, track, emergency state and address/
data source types. Mode S messages without a usable position can still supply
useful list entries. Registration/type/operator databases add information that
is not necessarily transmitted by the aircraft; label that enrichment and its
age rather than presenting it as direct RF truth.
[JSON definitions](https://github.com/wiedehopf/readsb/blob/5a43f40744ebbaf7f79f7ce9878f614a45609270/README-json.md).

`tar1090` supplies a browser map/list on top of readsb or dump1090-family data;
it is not the RF decoder. It can serve as a comparison/reference UI or possible
component. Neither its default installer nor a ready-made feeder distribution
was run: those could install web services or feeds outside this child's scope.
[tar1090 README](https://github.com/wiedehopf/tar1090/blob/9e1b6a48dcb7c4104f3f967f808df45e8f53d44c/README.md).

## Moving receiver position and the website map

Two different uses of boat GPS must be kept distinct:

| Use | Why it matters |
| --- | --- |
| Decoder receiver/reference location | Local/surface position decoding and range checks can depend on an appropriate receiver location |
| Website own-boat geometry | Own marker, follow/recenter, distance and true bearing must follow fresh boat position |

The inspected readsb accepts `gpsd_in`. Its TPV handler updates receiver
latitude/longitude and writes `receiver.json`, making mobile reception a real
candidate rather than assuming a permanently fixed station. However, that
handler's presence is not evidence of our required end-to-end GPS age/validity
policy. Source review alone does not prove handling of lost fix, disconnection,
stale repeated coordinates or frontend refresh.
[Input help](https://github.com/wiedehopf/readsb/blob/5a43f40744ebbaf7f79f7ce9878f614a45609270/help.h),
[GPS handler](https://github.com/wiedehopf/readsb/blob/5a43f40744ebbaf7f79f7ce9878f614a45609270/net_io.c#L4418).

For our page, range and true bearing should use the designated boat fix and each
aircraft's valid position, with stated units (for example nautical miles/degrees
true). Heading-up needs an actual heading input; position alone is insufficient,
and course over ground is unreliable as a bow direction when stationary.
Aircraft altitude labels must retain reference/type and must not silently become
height above the boat. A target without position belongs in the list, not at an
invented map coordinate. With stale GPS, retain absolute targets where valid
but mark own position stale and suppress live relative values.

Map data and renderer remain open. Offline behavior needs either a licensed,
locally available basemap or a useful boat-relative plot without tiles; an
online tile URL is not offline support. Optional external lookup, aircraft photos,
MLAT and aggregator feeds must not become hidden prerequisites. A moving boat
also should not be treated as a surveyed fixed MLAT station. No feeder or MLAT
registration is proposed by this research.

Candidate licenses are GPL-3.0 for AIS-catcher, GPL-3.0-or-later for this readsb
fork and GPL-2.0-or-later for tar1090, according to their license files/metadata.
Map tiles, aircraft databases and bundled libraries retain separate terms.
[readsb license](https://github.com/wiedehopf/readsb/blob/5a43f40744ebbaf7f79f7ce9878f614a45609270/LICENSE),
[tar1090 license](https://github.com/wiedehopf/tar1090/blob/9e1b6a48dcb7c4104f3f967f808df45e8f53d44c/LICENSE).
Build, decode, GPS and browser behavior remain untested.
