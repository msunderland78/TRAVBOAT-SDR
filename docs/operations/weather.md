# Marine Weather operations

Current selected runtime is [Aircraft 0.5.0](aircraft.md), preserving Weather.
The paths below retain the Weather milestone and its rollback history.

Deployed on BOATPI5 ARM64 on 2026-12-06, release
`/srv/travboat-sdr/releases/weather-20261206`, API/radio **0.4.0**. The owner
requested Weather after moving the Pi upstairs. This extends the existing
[NFM receiver/audio decision](../decisions/0004-vhf-acquisition-and-audio.md);
there is no new container, DSP library, USB permission or network listener.

## Listen and compare

Open `/marine-weather` on the existing HTTPS 9443 website and reload the whole
page after upgrading. Static asset URLs now include the application version.
Sign in with the existing account. Select a frequency, then **Start reception**;
selection and page navigation alone never retune. **Listen live** joins the
current stream without taking control. **Take control & tune** deliberately
replaces another browser's task. The confirmed frequency can differ from the
selected frequency; selection is only preparation for a command.

Weather defaults to **open squelch (0)**, automatic RF gain and 0 ppm. All seven
NOAA carriers from 162.400 through 162.550 MHz are enabled in 25 kHz steps.
The frequency is authoritative; WX labels follow the historical USCG convention:
WX2 162.400, WX4 162.425, WX5 162.450, WX3 162.475, WX6 162.500, WX7 162.525,
WX1 162.550 MHz. Frequencies were rechecked against
[NWS Weather Radio](https://www.weather.gov/nwr/) on 2026-12-06; labels follow the
[USCG table](https://navcen.uscg.gov/us-vhf-channel-information).
No station identity or forecast area is inferred from a peak.

**Compare & listen to strongest** explicitly interrupts listening, measures all
seven carriers with a one-second dwell each (about nine seconds including tuner
changes in the live test), and tunes the highest mean signal above local noise.
Audio resumes on that carrier. The table records time, gain, correction and each
channel's mean relative level and signal above noise. This is a channel comparison,
not a calibrated antenna test or a full-band spectrum sweep. Automatic tuner gain
and nearby signals can affect ranking. Check the actual speech and forecast area.
Result recall selects a carrier without retuning; Start reception applies it.
Comparison results remain in receiver memory until replaced or service restart.
Stop or another tune interrupts comparison and labels its partial results.

Save useful frequencies under **Your presets** for later recall. Ordinary
scan/seek use checked channels and require squelch above zero. Continuous weather
carriers can hold a scan indefinitely; **Resume scan** skips the current channel.
Compare is usually more useful than scan for finding weather broadcasts.

The shared player, live passband spectrum, recent activity, RF gain/correction,
local mute/volume and global Stop use the same path as VHF. A task on another
page is identified explicitly. Only one band can use this dongle at a time.
Listening is bounded to 10/30/60 minutes, remains active across page navigation,
and returns idle after service recovery. SAME/alert decoding, background alarms,
Canadian station packs and satellite images are not enabled by this module.

The owner confirmed clear, continuous weather speech on **WX5 / 162.450 MHz**
after the upstairs move. This is the first confirmed useful weather channel;
recheck reception when the boat or antenna moves.

## Selected runtime and rollback

Only API/radio were recreated. NGINX, certificates, accounts, SQLite schema,
parent device resolver, Wi-Fi and navigation were preserved. Images are
`travboat/sdr-api:weather-20261206` and `travboat/sdr-radio:weather-20261206`;
private `RELEASE.json` records the source commit and immutable image IDs.
The existing pinned driver and bias-tee-off patch remain unchanged.

Root-only `/etc/travboat/sdr/{runtime.env,service.env}.before-weather` retain the
VHF selection; an online SQLite backup is under `/var/lib/travboat-sdr/backups/`.
To roll back, stop the RF task and resolver timer, restore those two selectors,
and recreate only API/radio with the VHF base/private/receiver/generated Compose
files. Restart the resolver timer and verify idle, login and Home. Do not restart
navigation or change network configuration. A rollback was not executed here.
See [VHF operations](vhf.md) for command/ownership and failure semantics, and
[weather validation](../testing/2026-12-06-weather.md) for actual evidence.
