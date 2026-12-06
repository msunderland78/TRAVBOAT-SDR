# Marine VHF operations

Current runtime is [Aircraft 0.5.0](aircraft.md), which preserves these VHF controls.
The release paths below describe the earlier VHF checkpoint.

Selected on 2026-12-06 after the owner approved Home and authorized VHF.
Read [ADR 0004](../decisions/0004-vhf-acquisition-and-audio.md) and the
[validation record](../testing/2026-12-06-vhf.md). HTTPS, login, SQLite schema,
certificate, inbound policy and navigation are unchanged from the foundation.

## Using the website

1. Reload the browser once after a website upgrade (Cmd+R/Ctrl+R), then open Marine VHF. Select CH 16, another listed channel or a valid direct carrier.
   Selection/favorites do not tune automatically; the large readout shows the
   confirmed active receiver frequency separately.
2. Choose squelch, gain, correction and listening duration. Start reception sends
   an authenticated command and attempts local playback. If browser autoplay is
   blocked, press **Listen live**. Squelch **0** opens audio for diagnosis; the
   default **6 dB above noise** mutes weak/noisy channels. Change active settings
   using **Apply receiver settings**.
3. Volume, Mute live and Stop audio affect this device only. **Stop receiver**
   ends the shared RF task. Home and other pages can be visited while listening.
   A full reload may require Listen live again.
4. Check 2–32 voice carriers and choose Scan selected or Seek once. Dwell defaults
   to 0.8 seconds, hold after signal to 2 seconds. Scanning requires nonzero
   squelch. Resume skips a held carrier. Scan time-sharing has monitoring gaps.
5. Another browser can listen. It must explicitly use **Take control & tune** to
   change an existing controller's task. Operators can Stop a shared task.
   Stale commands fail and refresh state; they are not automatically retried.

Starts default to 30 minutes and can be set to 10 minutes or one hour. The visible
countdown stops acquisition at the end. Closing a browser or logging out does
not immediately stop the shared task. API restart/heartbeat loss and receiver
recovery do return it to idle; start again explicitly. There is no unattended
startup scan or automatic post-crash tuning.

The channel pack is **United States, checked 2026-12-06**. It is not a Canadian or
international selection. Duplex rows explicitly distinguish hearing ships and
shore. DSC/AIS are omitted from voice choices; source discrepancies and transition
notes remain attached. Full-band sweep, Home reception survey, the Weather page,
other listening/decoder modules and all marine exports remain unfinished.

## Runtime and ownership

- Source: `/srv/travboat-sdr/releases/vhf-20261206`.
- API/radio images: `travboat/sdr-api:vhf-20261206` and
  `travboat/sdr-radio:vhf-20261206`; app/backend version **0.3.0**.
- API image ID: `sha256:58f90fa70d434214b3db6201a8638ee67dc1626419173505821172d291abc5e8`.
- Radio image ID: `sha256:54033b8eee92d5260e81bac69897df4714b688f192d16d55adadea49b656b7a9`.
- Parent's protected `service.env`/`runtime.env` select the source/images and paths.
  `RELEASE.json` records committed revisions and actual image IDs after closeout.
- `/var/lib/travboat-sdr/ipc` is root:10001 mode 2770; `receiver.sock` is mode 0660.
  Radio writes the socket with inherited group 10001; API connects through its
  own group. No browser can invoke the parent resolver or Docker.
- Receiver status remains in `/var/lib/travboat-sdr/radio-state/status.json`, API
  read-only. Command audit is `commands.jsonl`, rotating at 256 KiB plus two
  backups. IQ/audio are streamed in memory; no automatic recordings are stored.
- Radio limits are 1.5 CPUs, 256 MiB and 48 PIDs. API retains 0.5 CPU/512 MiB.
  OpenBLAS/OMP are limited to one thread. Dependencies are hash-locked separately
  in `deployment/requirements-radio.lock`; base and driver digests remain pinned.
- API heartbeat is two seconds; missing heartbeat for ten seconds ends acquisition.
  Receiver observations expire after twelve seconds. The five-second parent
  resolver restores failed/stopped receiver containers, using locally built images.

Actual sample flow is 1.536 Msample/s IQ → 48 ksample/s FM demodulation → 24 kHz
mono PCM → one 64 kbit/s MP3 encoder per listened epoch. An eight-block IQ queue
counts software drops. RTL hardware samples contain no sequence counter here:
USB transport loss remains **unmeasured**, even when software drops are zero.
The live spectrum spans ±96 kHz around the selected carrier. History holds at
most 40 observations in memory and shows the latest twelve in the table.

## Stop, troubleshooting and rollback

Use website Stop receiver for an RF task. To stop the supervisor or release USB,
stop `sdr-receiver-reconcile.timer` first, then stop only the radio container;
otherwise the parent restores it. Preserve the exact-device rule, other Realtek
CDC device, bias-tee-off patch and navigation. See the
[Home host record](home-status.md) for the established device boundary.

If the Receiver panel stays at **Checking** and the player still says **Audio
diagnostics** without Listen live, the tab has the old application script. Reload
the whole page; navigating between sections alone only replaces the panel. The
first owner VHF trial exposed this mixed old-shell/new-panel state; reload restored
Start reception and live playback.

When audio is quiet, check the confirmed frequency, active sample count, local
volume, squelch and current signal above noise separately. A playing media clock
proves the stream path, not voice. Leave gain comparisons qualified by the gain
setting; a quiet marine channel does not diagnose antenna health. Actual antenna
orientation, length, coax and coverage still need verification.

Before upgrade, stop the selected task, retain selectors/images and use an online
SQLite backup. The pre-VHF selectors are retained as `runtime.env.before-vhf` and
`service.env.before-vhf`; the Home release/images remain. To roll back, stop the
resolver timer and RF task, restore those selectors, then recreate only API/radio
with the old Home base/private/receiver/generated Compose files. Restart the timer.
Old images ignore the added IPC directory. Database schema and user credentials
have not changed; no navigation restart or certificate rollback is needed.
Full release rollback and host boot remain untested procedures.
