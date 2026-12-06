# Marine VHF voice and weather reception

Research date: 2026-12-06. This is a receive-only channel reference and website
requirements analysis, not a configured channel database or test procedure.
The operating area and antenna are not yet confirmed. U.S. information is the
baseline below; Canada and international profiles must retain their own uses,
aliases, effective dates and station schedules.

## CH 16 and the marine listening experience

**One of the first future goals is intelligible CH 16 reception at 156.800 MHz,
using narrowband FM (NFM), with sound from the logged-in browser's speakers.**
CH 16 carries distress, safety and calling traffic. CH 09 is 156.450 MHz boater
calling; CH 13 is 156.650 MHz bridge-to-bridge navigation safety. Coast Guard
marine safety broadcasts on CH 1022 / 22A, 157.100 MHz, are announced on CH 16.
[USCG channel information](https://navcen.uscg.gov/us-vhf-channel-information),
[USCG marine safety broadcasts](https://navcen.uscg.gov/marine-safety-information-broadcasts).

A carrier/activity meter, confirmed tuning and a successful stream connection
are different evidence from understood voice at the client. CH 16 may be quiet;
silence alone cannot establish either failure or success. Continuous weather
radio is a useful comparison when available. Record observation time, settings,
antenna and actual heard traffic separately from an empty channel observation.
No reception was attempted during this research.

Marine channel spacing is normally 25 kHz in the referenced plan; the USCG
lists voice emissions as 16KF3E/16KG3E. **Channel spacing is not demodulator
filter width.** An adjustable NFM filter around the voice signal is needed;
roughly 16 kHz is a research starting point, not an accepted preset. A very narrow
filter can distort voice, while an unnecessarily broad one adds noise/adjacent
traffic. Squelch must not hide weak audio during diagnosis.
[International channel table](https://navcen.uscg.gov/international-vhf-marine-radio-channels-freq).

Product implications: CH 16/09 shortcuts, clearly confirmed frequency and mode,
searchable purpose/aliases, favorites, squelch, local audio controls, scan dwell,
hold and resume. A scan only hears a channel while visiting it; a priority revisit
is not uninterrupted watch. Show the monitoring interruption whenever the
receiver is used for another page. Signal/activity history needs timestamps and
gain/filter settings; raw levels from different configurations are not directly
comparable calibrated field strengths.

## Understand ship versus shore frequencies

The USCG table is expressed from a **ship radio's** perspective. On a duplex
channel, “ship transmit” is what this SDR tunes to hear ships; “ship receive”
is what it tunes to hear the shore station. Both are receive selections for us.
For example, CH 20 has 157.000 MHz ships and 161.600 MHz shore, whereas CH 1020
/ 20A is simplex 157.000 MHz. Those are different records.
[USCG table](https://navcen.uscg.gov/us-vhf-channel-information).

The website should present “Hear ships” and “Hear shore” where needed, rather
than a confusing SDR “TX” control. Aliases such as 22A and 1022 refer to the same
U.S. simplex choice. Prefix 10 replaces lower-leg A notation; prefix 20 replaces
upper-leg B notation. Do not generate all channel numbers by incrementing a
frequency: numbering interleaves, some channels are duplex, and regional use
differs. A record needs region, current label, aliases, actual receive carrier,
service/mode, voice-scan eligibility, source/effective date and any local limits.

## U.S. channel snapshot

Frequency facts below reproduce the complete set of rows in the current USCG
U.S. table; purposes are shortened. “Same” means the ship-receive column equals
the ship-transmit column. A dash means the source lists no ship-transmit value.
This does not assert that a local station is on air. VTS = vessel traffic
service; VDSMS = permitted small-message digital service in the source table.
The source was available through its indexed text; direct page retrieval was
blocked during this session. Verify again before importing operational presets.
[USCG U.S. VHF channel information](https://navcen.uscg.gov/us-vhf-channel-information).

| Current channel | Older label | Ship transmit MHz: hear ships | Ship receive MHz: hear shore | Published use / qualification |
| --- | --- | --- | --- | --- |
| 1001 | 01A | 156.050 | Same | Port/commercial/VTS; New Orleans / Lower Mississippi |
| 1005 | 05A | 156.250 | Same | Port/VTS; Houston, New Orleans, Seattle |
| 06 | 06 | 156.300 | Same | Intership safety |
| 1007 | 07A | 156.350 | Same | Commercial; VDSMS |
| 08 | 08 | 156.400 | Same | Commercial intership; VDSMS |
| 09 | 09 | 156.450 | Same | Boater calling, commercial/noncommercial; VDSMS |
| 10 | 10 | 156.500 | Same | Commercial; VDSMS |
| 11 | 11 | 156.550 | Same | Commercial/VTS in selected areas; VDSMS |
| 12 | 12 | 156.600 | Same | Port/VTS in selected areas |
| 13 | 13 | 156.650 | Same | Bridge-to-bridge navigation safety |
| 14 | 14 | 156.700 | Same | Port/VTS in selected areas |
| 15 | 15 | — | 156.750 | Environmental receive-only entry; see legacy note below |
| 16 | 16 | 156.800 | Same | Distress, safety and calling |
| 17 | 17 | 156.850 | Same | State/local government maritime control |
| 1018 | 18A | 156.900 | Same | Commercial; VDSMS |
| 1019 | 19A | 156.950 | Same | Commercial; VDSMS |
| 20 | 20 | 157.000 | 161.600 | Duplex port operations |
| 1020 | 20A | 157.000 | Same | Simplex port operations |
| 1021 | 21A | 157.050 | Same | U.S. Coast Guard |
| 1022 | 22A | 157.100 | Same | Coast Guard liaison / safety broadcasts announced on 16 |
| 1023 | 23A | 157.150 | Same | U.S. Coast Guard |
| 24 | 24 | 157.200 | 161.800 | Public correspondence; VDSMS; 2030 transition |
| 25 | 25 | 157.250 | 161.850 | Public correspondence; VDSMS; 2030 transition |
| 26 | 26 | 157.300 | 161.900 | Public correspondence; VDSMS; 2030 transition |
| 27 | 27 | 157.350 | 161.950 | Public correspondence; transition discrepancy below |
| 28 | 28 | 157.400 | 162.000 | Public correspondence; transition discrepancy below |
| 1063 | 63A | 156.175 | Same | Port/commercial/VTS; New Orleans / Lower Mississippi |
| 1065 | 65A | 156.275 | Same | Port operations |
| 1066 | 66A | 156.325 | Same | Port operations |
| 67 | 67 | 156.375 | Same | Commercial intership; Lower Mississippi bridge-to-bridge |
| 68 | 68 | 156.425 | Same | Noncommercial; VDSMS |
| 69 | 69 | 156.475 | Same | Noncommercial; VDSMS |
| 70 | 70 | 156.525 | Same | DSC digital, not a voice channel |
| 71 | 71 | 156.575 | Same | Noncommercial; VDSMS |
| 72 | 72 | 156.625 | Same | Noncommercial intership; VDSMS |
| 73 | 73 | 156.675 | Same | Port operations |
| 74 | 74 | 156.725 | Same | Port operations |
| 77 | 77 | 156.875 | Same | Port operations, intership |
| 1078 | 78A | 156.925 | Same | Noncommercial; VDSMS |
| 1079 | 79A | 156.975 | Same | Commercial; also noncommercial on Great Lakes; VDSMS |
| 1080 | 80A | 157.025 | Same | Commercial; also noncommercial on Great Lakes; VDSMS |
| 1081 | 81A | 157.075 | Same | U.S. government environmental protection |
| 1082 | 82A | 157.125 | Same | U.S. government |
| 1083 | 83A | 157.175 | Same | U.S. Coast Guard |
| 84 | 84 | 157.225 | 161.825 | Public correspondence; VDSMS; 2030 transition |
| 85 | 85 | 157.275 | 161.875 | Public correspondence; VDSMS; 2030 transition |
| 86 | 86 | 157.325 | 161.925 | Public correspondence; VDSMS; 2030 transition |
| 87 | 87 | 157.375 | Same | Public correspondence; VDSMS |
| 88 | 88 | 157.425 | Same | Commercial intership; VDSMS |
| AIS 1 | AIS 1 / 87B | 161.975 | Same | AIS digital; also identified as 2087 |
| AIS 2 | AIS 2 / 88B | 162.025 | Same | AIS digital; also identified as 2088 |

The AIS alternate labels supplement the U.S. table using the
[international table](https://navcen.uscg.gov/international-vhf-marine-radio-channels-freq).
Keep AIS/DSC out of an ordinary voice scan. Noise bursts are not decoded AIS or
DSC; the [AIS note](ais-and-adsb.md) describes the separate path. Some listed
voice channels also allow VDSMS, so not every signal on a voice-capable channel
will be speech.

Source qualifications that must survive any later data import:

- The U.S. table omits some internationally numbered channels, including 75/76;
  absence is not permission to invent a U.S. preset. Its CH 15 text retains a
  legacy Class C EPIRB reference; this research does not claim that service is
  currently operational.
- Its note b identifies channels 24/84/25/85/26/86 for the 1 January 2030
  transition. Rows 27/28 also carry a 2030 warning, while note c separately
  describes WRC-19 replacement by 1027/1028 and says FCC recognition is pending.
  Preserve that discrepancy for a current FCC/ITU check, rather than collapsing
  U.S. and international plans into one timeless table.
- The international table's displayed 1028 row repeats 157.350 MHz, conflicting
  with the U.S. explanatory note's 157.400 MHz. Do not blindly scrape that row
  into a channel plan. Regional authority and effective date need reconciliation.

[USCG table and notes](https://www.navcen.uscg.gov/us-vhf-channel-information),
[international table and notes](https://navcen.uscg.gov/international-vhf-marine-radio-channels-freq).

Canada also has a changing VHF/VDES plan. The current
[ISED maritime-band decision](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/learn-more/key-documents/consultations/decision-policy-technical-and-licensing-framework-vhf-maritime-frequency-bands)
is a separate source for regional research. The U.S. Great Lakes exceptions
above do not establish all Canadian uses. No full Canadian or global operational
channel pack has been approved here.

## NOAA marine weather listening

NOAA Weather Radio broadcasts continuously on seven VHF frequencies. It carries
forecasts, warnings and other hazards; marine product availability depends on
the transmitter/service area. Use NFM voice, with independent station identity,
coverage and last-heard data. Frequency is the reliable label: WX numbering
varies between manufacturers and frequency-sorted versus historical schemes.
[NWS Weather Radio](https://www.weather.gov/nwr/),
[NWS marine dissemination](https://www.weather.gov/marine/nws_dissemination).

| Frequency MHz | Common historical WX label | Frequency-sorted position |
| --- | --- | --- |
| 162.400 | WX2 | 1 |
| 162.425 | WX4 | 2 |
| 162.450 | WX5 | 3 |
| 162.475 | WX3 | 4 |
| 162.500 | WX6 | 5 |
| 162.525 | WX7 | 6 |
| 162.550 | WX1 | 7 |

Historical labels are from the [USCG weather table](https://navcen.uscg.gov/us-vhf-channel-information).
These frequencies are distinct from CH 1022 marine safety broadcasts and AIS.
The strongest channel may not carry the most relevant forecast. The UI should
allow listening comparison, station labels, saved preferences and quick return
after a survey. Because weather is continuous, ordinary “stop at any signal”
seek can stop at almost every receivable station; signal ranking is more useful
than pretending there are intermittent conversations to scan for.

SAME carries location/event information separately from the legacy 1050 Hz
attention tone. Hearing weather audio does not prove alert decoding. Optional
alert support would need parsing, affected-area filtering, timestamps/expiry,
test-message identification and deduplication. Reception interruptions must be
visible; a browser tab that is muted or closed is not proof an alert will sound.
[NWS SAME explanation](https://www.weather.gov/nwr/usingsame),
[NWS warning-tone explanation](https://www.weather.gov/maf/top_nwr).

**Canadian change:** the Canadian Coast Guard's 2026 Radio Aids publication
states Weatheradio/Hello Weather ceased providing marine observations/forecasts
on March 16, 2026; Coast Guard continuous marine broadcasts remain available.
Do not ship old Weatheradio transmitter lists as current coverage. Canadian
marine stations/channels/schedules need the applicable regional Radio Aids data.
[2026 Radio Aids, section 5.9.3](https://www.canada.ca/en/canadian-coast-guard/corporate/publications/radio-aids-marine-navigation/environment-climate-change-marine-ice-warning-forecast-programs.html).

No local marine/weather station was selected because the reception location and
antenna remain unknown. The future website can cache dated station information
for onboard use; WAN access must not be needed to tune an already saved carrier.
