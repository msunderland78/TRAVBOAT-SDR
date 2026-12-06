# Aircraft Voice operations

Selected release: `/srv/travboat-sdr/releases/aircraft-controls-20261206`, API
**0.5.1** / radio **0.5.0**, built natively on BOATPI5 ARM64. Aircraft AM extends the existing
three-service Compose stack; see [ADR 0005](../decisions/0005-aircraft-am.md).
Weather/VHF retain their NFM demodulation and controls. ADS-B remains unfinished.

## Listening controls

Reload the website after upgrading, open `/aircraft-voice`, select a channel and
press **Start reception**. Selecting a channel, stepping ±25 kHz or navigating
between pages never retunes on its own. The large readout and LIVE AM badge show
confirmed tuning. The shared **Listen live** button joins an active stream;
**Take control & tune** explicitly replaces another browser's task.

Move **Squelch selection**, then press **Apply receiver settings**. The text
below it shows the actual applied value and any unapplied changes. If another
browser controls this section, the button becomes **Take control & apply
settings**: it transfers control and applies squelch/gain/PPM at the current
confirmed carrier, preserving the timer even if a different carrier is selected.
Audio briefly reconnects. Applying is unavailable while idle, while another
section is active, or during a weather comparison. Squelch is shared by listeners;
local volume remains independent.

The owner's five test channels are built-in named selections, independent of
personal saved presets:

| Label | MHz | Qualification |
| --- | --- | --- |
| DCA Tower | 119.100 | Washington Tower |
| Potomac Approach | 119.850 | West/south sector |
| DCA Final Approach | 124.700 | FAA approach/departure listing; Final Approach label corroborated by AirNav |
| DCA ATIS | 132.650 | Repeating D-ATIS/airport information |
| Potomac Departure | 118.950 | West sector |

The owner reports a listening location about three miles west of DCA. This is
not a coverage guarantee; aircraft can be audible while ground transmissions
are obstructed. Short quiet observations are inconclusive. Frequencies and
source dates are in the [channel pack](../../config/bands/us-dca-aircraft-2026-12.json).
The [FAA airport diagram](https://www.faa.gov/aero_docs/dtpp/2612/00443AD.PDF)
confirms Tower/ATIS; the
[FAA Chart Supplement](https://aeronav.faa.gov/Upload_313-d/supplements/CS_NE_20261029.pdf)
indexed entry supplies sector assignments, corroborated by
[AirNav KDCA](https://www.airnav.com/airport/KDCA?simple=True).

AM uses a nominal 12 kHz RF passband and 250–3,400 Hz voice audio. Automatic RF
gain, 0 ppm and open squelch are initial settings for diagnosis. Increase squelch
to suppress idle noise after confirming reception; scan/seek require a value
above zero. Scan defaults to the four intermittent voice channels, with ATIS
unchecked because its continuous carrier can hold the scan. Resume skips a held
channel. All five can be selected explicitly. Save useful selections as named
AM presets. **Use presets for scan** adds saved frequencies to the current
channel list and checks them, including frequencies outside the five DCA examples.
Scan requires 2–32 valid carriers; presets themselves persist across page reloads.
Local mute/volume do not affect the shared receiver.

Direct entry is restricted to U.S. 25 kHz carriers, 118.000–136.975 MHz. 8.33 kHz
channel designators are not enabled or rounded. This profile does not implement
a worldwide assignment database or guarantee voice use on arbitrary carriers.
Listening ends at the selected 10/30/60-minute duration or Stop; API/radio recovery
returns idle. One receiver means switching to weather/VHF interrupts aircraft
listening. Home and page navigation preserve the current task and audio.

## Deployment and rollback

Images: `travboat/sdr-api:aircraft-controls-20261206` and
`travboat/sdr-radio:aircraft-20261206`. Protected release/image selectors are
updated, but gateway/TLS, login, SQLite schema, USB policy, parent services,
Wi-Fi and navigation are unchanged. The source commit/image IDs are recorded
privately in the release's `RELEASE.json`.

The controls update recreates only the API; the radio image/container remains
unchanged. Its recovery heartbeat returns acquisition idle; the test carrier was
explicitly restored. Pre-controls selectors are retained as
`/etc/travboat/sdr/{runtime.env,service.env}.before-controls`, with an online
SQLite backup. Restoring these selectors and recreating only the API rolls back
the UI patch to 0.5.0; stop the resolver timer during the operation, restart it
afterward and verify idle/Home/login. This rollback has not been exercised.

Pre-aircraft selectors are retained as
`/etc/travboat/sdr/{runtime.env,service.env}.before-aircraft`; an online database
backup is under `/var/lib/travboat-sdr/backups/`. To roll back, stop RF and the
resolver timer, restore the two selectors, recreate only API/radio with the
Weather base/private/receiver/generated Compose files, restart the resolver timer
and verify idle/Home/login. Do not restart navigation. Rollback remains an
untested procedure. The [Weather runbook](weather.md) retains the shared stream,
control and earlier recovery details. Actual checks are recorded in
[Aircraft validation](../testing/2026-12-06-aircraft.md).
