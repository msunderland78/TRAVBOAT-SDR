# NAVTEX and HF Weather Fax — 2026-12-12

The owner added two website destinations: **NAVTEX** (the intended spelling of
“NATEX”) and **Weather Fax (HF)**. This increment provides documentation and
temporary pages only. No decoder, station pack, sampling change or RF test is
selected. Live setup is a later owner-selected task.

## NAVTEX: maritime text

NAVTEX broadcasts maritime safety information, including navigation warnings,
weather and search-and-rescue bulletins. International service uses **518 kHz**
in English; national services can use **490 kHz** or **4209.5 kHz**. The first two
are medium wave, so NAVTEX must not be described as exclusively HF. NWS lists
regional exceptions; none of these references establish reception at the boat.
See [NWS international broadcasts](https://www.weather.gov/marine/international).

The [IMO NAVTEX Manual, 2018 edition](https://wwwcdn.imo.org/localresources/en/OurWork/Safety/Documents/MSC.1-Circ.1403-Rev.1%20-%20REVISED%20NAVTEX%20MANUAL%20%28Secretariat%29.pdf)
describes the text envelope: `ZCZC B1B2B3B4`, message body, then `NNNN`.
`B1` identifies the transmitter coverage area, `B2` the subject, and `B3B4`
the serial number. Its technical annex references collective B-mode direct
printing; NWS describes reception using SITOR in forward-error-correction mode.

Future application requirements: retain raw text and reception time; separate
station identity from a reused transmitter letter; show subject, serial, quality
and incomplete messages. Group repeats using station/frequency/header and time
context rather than discarding all future messages with a reused serial.
Handle serial `00` explicitly. Document filtering, retention and critical-message
handling before enabling it; no claim of certified GMDSS equipment or guaranteed
continuous monitoring follows from this experimental shared receiver.

The placeholder offers a message-inbox empty state and planned filtering,
message detail and saved-text tools. It contains no example warning presented
as received traffic.

## Weather Fax: charts over HF radio

Radiofacsimile carries chart images over radio; it is separate from NOAA VHF
voice, NAVTEX text and direct weather-satellite reception. HF broadcasts can
carry surface analyses, wind/wave forecasts and other chart products. NOAA's
[radiofax chart index](https://www.weather.gov/marine/radiofax_charts) links
stations and products. Internet copies must retain internet provenance.

The [NWS radiofax FAQ, question 20](https://www.weather.gov/marine/faq)
distinguishes a published assigned frequency from a conventional USB receiver's
dial frequency: typically **1.9 kHz lower**, yielding **1500 Hz black**, **1900 Hz
centre** and **2300 Hz white**. A decoder accepting IQ may use another tuning
contract. Store assigned frequency, actual tuned frequency and any offset
separately; apply an offset exactly once, only after the adapter is chosen.

The [NWS worldwide radiofax schedule](https://www.weather.gov/media/marine/rfax.pdf)
retrieved for this note is dated **March 7, 2025**. Its station tables include
**120 lines/minute, IOC 576** profiles. These are format references, not universal
defaults or a verified current station schedule. Recheck publication date,
frequency, UTC schedule, line rate and index of cooperation before configuration.

Future capture/decode must show progress, stop, phasing/alignment and partial
results; preserve source recording/settings and decoder version. Keep chart
issue/valid time separate from RF reception time. Provide gallery, fit/zoom/pan,
slant/alignment correction, downloads and offline re-decoding. Scheduling is an
optional later capability with explicit enablement and receiver conflicts.

## V3 and integration limits

The [V3 manufacturer guide](https://www.rtl-sdr.com/rtl-sdr-blog-v-3-dongles-user-guide/)
describes direct sampling at approximately **500 kHz–28.8 MHz**, with driver
differences and medium-wave attenuation in some batches. **490 kHz is below that
nominal range; 518 kHz is close to its lower edge.** Neither should be promised
without actual evidence. Read the existing [driver research](drivers-and-software.md)
before selecting the sampling path. Verify the installed antenna, filter/coax
response, interference, gain behavior and return to VHF; no hardware purchase,
bias-tee change or antenna modification is authorized by these page additions.

Both modules inherit the one-receiver arbitration, explicit bounded start/stop,
idle recovery, local assets, roles and storage limits. Decoder selection,
ARM64 packaging/licenses, actual MF/HF sensitivity, local stations and quotas
remain open. No new service, host port, navigation feed or shared alert/export
contract is introduced. Test software against permitted recordings before live
acceptance; the existing Aircraft recording control is not a NAVTEX/fax recorder.
