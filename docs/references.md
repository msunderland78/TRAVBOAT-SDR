# Research and supplied references

The [2026-12-06 research collection](research/README.md) contains the detailed
driver, channel, broadcast, AIS/ADS-B and satellite findings, with primary links
beside the claims. Its [upstream snapshot](research/upstream-snapshot.json)
records exact reviewed source commits and release/ARM64 asset metadata. These
are research candidates, not chosen versions or verified installations.

The owner's latest starting sources were all reviewed:

- [RTL-SDR quick start](https://www.rtl-sdr.com/rtl-sdr-quick-start-guide/)
- [SDR++](https://github.com/AlexandreRouma/SDRPlusPlus)
- [ADS-B tutorial](https://www.rtl-sdr.com/adsb-aircraft-radar-with-rtl-sdr/)
- [NOAA satellite tutorial](https://www.rtl-sdr.com/rtl-sdr-tutorial-receiving-noaa-weather-satellite-images/)
- [nrsc5 HD Radio decoder](https://github.com/theori-io/nrsc5)

The NOAA article was supplied for AIS as well; the corrected AIS reference is
[Cheap AIS Ship Tracking](https://www.rtl-sdr.com/rtl-sdr-tutorial-cheap-ais-ship-tracking/).
The owner clarified “airplay” as Airspy/SDR# guidance. See the driver research
for why that does not mean an Airspy hardware driver is required for the V3.

## NAVTEX and HF Weather Fax addition — 2026-12-12

The [new research note](research/navtex-and-weather-fax.md) links the IMO NAVTEX
Manual, NWS international broadcasts, radiofax chart index, tuning FAQ and dated
worldwide schedules, plus the V3 manufacturer guide. It distinguishes text from
HF charts and records the receiver's low-frequency uncertainty. This work adds
scope and placeholders only; station/decoder configuration remains deferred.

## Earlier initialization references

Primary sources opened on 2026-12-06:

- [RTL-SDR Blog V3 user guide](https://www.rtl-sdr.com/rtl-sdr-blog-v-3-dongles-user-guide/):
  model-specific direct sampling and software-controlled bias tee. The guide
  describes HF reception around 500 kHz–28.8 MHz through direct sampling;
  antenna suitability, aliasing and driver behavior need evaluation. Bias tee
  supplies DC to compatible external equipment; it is not an RF transmitter and
  must not be enabled casually.
- [RTL-SDR Quick Start Guide](https://www.rtl-sdr.com/rtl-sdr-quick-start-guide/):
  setup/troubleshooting starting point with Linux guidance. Generic guide steps
  are not evidence of Ubuntu 26.04 ARM64 compatibility or authorization to change
  the boat's host driver binding.
- [RTL-SDR.com](https://www.rtl-sdr.com/): selected broad research source from
  the parent project. Verify each chosen package against its own upstream.

The V3 guide links the [RTL-SDR Blog driver repository](https://github.com/rtlsdrblog/rtl-sdr-blog).
It is a research candidate; no driver version, package/image, license decision
or installation has been selected here. Verify those before adoption.

The detailed [website guide](website-guide.md) adds the owner's clarified page
purposes and a close review of all 12 images. Also reviewed on 2026-12-06:
[rtl_433 upstream documentation](https://github.com/merbanan/rtl_433), covering
known-device decoders, pulse analysis, flexible decoding, signal capture and
file replay as candidate capabilities for the sensor investigation workflow.
No complete backend or package version has been selected or installed.

The [FAA ADS-B resources](https://www.faa.gov/air_traffic/technology/equipadsb/resources)
were checked on 2026-12-06 for the distinction between 1090 MHz ADS-B equipment
and 978 MHz UAT. This identifies receiver research questions; it does not select
coverage, a decoder or a dual-band implementation for BOATPI5.

The [picture catalog](../Website-Pictures/README.md) describes the 12 images
visually reviewed during initialization. The [manual catalog](../DOCUMENTS/README.md)
records the preserved local PDF. [reference-manifest.json](reference-manifest.json)
stores byte sizes and SHA-256 hashes. The PDF was inventoried, not parsed or
rendered in this session. Original authorship/rights remain with their sources;
reference import is not a project-wide license grant.

## Owner PPM screenshots

The [two calibration photos](../PPM%20Photos/README.md) illustrate aligning a
weather carrier with its nominal frequency. They are preserved unchanged and
manifested; their 27 ppm value is not a setting for our dongle.
