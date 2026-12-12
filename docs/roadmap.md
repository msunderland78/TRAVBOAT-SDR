# Roadmap

**Scope extension, 2026-12-12:** NAVTEX and Weather Fax (HF) are pages 12 and 13.
Documentation and temporary pages are complete; radio/decoder setup is
explicitly deferred. The thirteen-page `marine-pages-20261212` website is deployed,
API 0.10.1 with unchanged radio 0.10.0. See the
[deployment record](testing/2026-12-12-marine-pages-deployment.md),
[research](research/navtex-and-weather-fax.md) and
[placeholder validation](testing/2026-12-12-marine-bulletins.md).

**2026-12-12:** the owner has used 0.9.0 on the air, approved recordings and
started item 3. The Record control is deployed as `recording-20261212`, 0.10.0.

**2026-12-09:** the owner selected items 1–4 of the
[Claude upgrade plan](../CLAUDE%20REVIEW/CLAUDE-UPGRADE.md), one at a time. Items
1, 2 and 4 are deployed on BOATPI5 as `voice-upgrade-20261209`, API/radio 0.9.0.
None of it has been measured on a real signal or heard yet. Item 3 waits for the
owner's decision on recordings. See the M section below.

**Owner pause, 2026-12-06 (historical):** stopping for that day with aviation
reception working. This backlog still does not schedule unattended work.

**2026-12-06:** research/planning and the deployed website foundation are complete
as implementation milestones. Physical-browser acceptance is still in progress.
Live Home identity/readiness and exact-device access are now implemented at the
owner's request. Home was approved; Marine VHF now has live acquisition/audio,
controls and scanning. Weather now adds seven-carrier listening and comparison;
upstairs boot recovery and strong weather signals pass. The owner confirms clear, continuous weather speech on WX5. CH 16 voice and
broader coverage/operational acceptance remain open. See [Weather evidence](testing/2026-12-06-weather.md).
Aircraft Voice now adds U.S. 25 kHz AM controls and DCA presets; the owner now
confirms aviation reception is working. Broader coverage and remaining
physical-browser/operational gates are separate.
Follow the [implementation plan](implementation-plan.md),
[module workbook](planning/module-workbook.md) and
[validation workbook](planning/validation-and-operations.md).

## Completed foundations and evidence

- [x] Independent Git repository, exclusions, scaffold checks and attribution/sync.
- [x] Preserve/catalog all 12 design images and local manufacturer PDF.
- [x] Review every picture and document all eleven page goals in README/AGENTS
  and the detailed website guide, including AM/ADS-B without dedicated pictures.
- [x] Research drivers, SDR++, marine/weather channels, aircraft AM, FM/AM/HD,
  AIS, ADS-B and current weather-satellite candidates with dated sources.
- [x] Read-only host observation: RTL2838 descriptor, DVB driver claim, current USB
  permission limitation, free port 9443 and resource snapshot; no RF/host changes.
- [x] Propose Compose architecture, Python/HTML stack, browser audio, ownership,
  storage/recovery, independent modules and step-by-step testing gates.
- [x] Record owner's initial self-signed server certificate/browser bypass and
  later existing-internal-CA migration; propose expiry 2029-01-02 00:00 UTC.

## F0/F1 — Entire website structure first

- [x] Implement typed contracts, capability registry and the original eleven stable routes.
- [x] Extend source to thirteen routes with NAVTEX inbox and HF fax gallery placeholders.
- [x] Deploy the new page shells as `marine-pages-20261212` at the owner’s request.
- [x] Build NGINX/API containers, responsive shell, shared player, local login,
  role enforcement, persistence and clearly marked unfinished features.
- [x] Add synthetic audio and honest unavailable adapters; no radio/decoder dependency.
- [ ] Add module-specific replay adapters when those modules are selected.
- [ ] Add an explicit website-version change/reload prompt for long-lived tabs;
  current upgrade procedure requires a full browser reload.
- [x] Build/run ARM64 images; validate Compose/NGINX and initial migration.
- [x] Inventory direct Python package licenses and actual FFmpeg build license.
- [ ] Complete transitive/image redistribution review and select project license.
- [x] Deploy foundation on 9443 with parent-owned private bindings/certificate.
- [ ] Test actual certificate bypass, HTML audio and optional PCM/worklet on
  Mac/PC/tablet/iPhone browsers; record unsupported/unavailable device gates.
- [x] Validate offline assets, API replacement/persistence, two-client audio and all page layouts.
- [x] Confirm owner hears the synthetic tone; adjust its initially low level.
- [ ] Complete physical Safari/iOS/other-device checks and optional PCM/worklet proof.

## R0 — Shared receiver foundation

- [x] Open the exact selected receiver; query tuner/library/mode, clocks and gain capabilities.
- [x] Release only its DVB interface; establish exact-node/group access and documented rollback.
- [x] Add a dedicated idle receiver owner and live Home identity/readiness/freshness.
- [x] Verify competing open is busy, Refresh preserves one open, and stale/recovery behavior.
- [x] Record owner-reported supplied telescopic antenna and dated U.S. VHF pack.
- [ ] Independently verify antenna dimensions/orientation/coax/filter/LNA and coverage.
- [x] Prove bounded acquisition, software bias-tee-off settings, ownership, Stop
  and scoped crash recovery without disturbing navigation.
- [ ] Verify physical exact-device hotplug and antenna-port voltage if required.
- [x] Add shared NFM audio/FFT path; measure short load and software queue drops.
- [ ] Measure sustained load/thermal behavior and hardware transport loss.
- [ ] Verify HF/Q-branch sampling separately before AM/HF acceptance.

## M — Select modules independently

These checkboxes mean full applicable base capability acceptance, not just a
working page shell. Optional enhancements remain separately tracked per card.
The order is the owner's choice: VHF → AIS → Aircraft Voice → ADS-B is supported.
Marine Weather remains a priority; no preceding navigation tab must be completed.

- [x] Home live hardware/host status, versions, Refresh and stale/error handling.
- [ ] Home bounded RF survey, cancellation and stored measured results.
- [x] Marine VHF first implementation: NFM/audio, bounded CH 16 observation,
  U.S. channels, scan/seek/stop, control handover and current-passband FFT.
- [ ] Marine VHF acceptance: intelligible voice/coverage, full-band sweep and
  remaining physical-device/operational gates in the validation record.
- [x] Marine Weather NFM controls and seven-channel comparison deployed; browser
  stream checks pass; owner confirms clear continuous WX5 speech. SAME optional.
- [x] Aircraft Voice U.S. 25 kHz AM implementation, DCA examples and scan/audio.
- [x] Shared voice waterfall with local bounded snapshot history, display zoom/color/Pause/Clear and stale/retune handling.
- [x] Fine 23.44 Hz FFT, shared zoom to ±1 kHz, weather measurement marker and explicit serial-bound persisted PPM calibration; continuous IQ streaming remains separate future work.
- [ ] Evaluate denser/higher-resolution FFT streaming if needed for short bursts or fine-frequency inspection.
- [x] Owner confirms aviation radio is working on 2026-12-06.
- [ ] Complete broader aircraft coverage and remaining physical-browser/operational gates.
- [ ] The owner reports a Flamingo+ FM v2 filter and ferrite chokes fitted (2026-12-09). Record matched with/without observations, using the gain measurement, without assuming its benefit.
- [x] Owner-selected fixed 8 kHz AM profile, applied PPM feedback and explicit RTL AGC off/manual-gain trial.
- [x] Upgrade item 1 (API/radio 0.7.0): converter headroom and rail-hit readout, two-second averages and a bounded gain-step measurement with a suggested gain on the three voice pages; tested offline with synthetic signals.
- [x] Deployed on BOATPI5 on 2026-12-09 as `voice-upgrade-20261209`; idle-state and browser checks pass; DSP cost measured offline on the device.
- [ ] With the owner present: a gain measurement on ATIS and on a weather channel, checking step timing, CPU, dropped samples and status size.
- [x] Upgrade item 2 (API/radio 0.8.0): squelch reading over the whole block with smoothing, 1.5 dB hysteresis and a 0.4 s hang time; tested offline with synthetic signals.
- [ ] Owner listening on DCA Tower at squelch 3 and 6; scan and seek on real traffic; then choose the default squelch.
- [x] Upgrade item 3, step 1: explicit channel recordings on Aircraft Voice (source 0.10.0, [record](testing/2026-12-12-recording.md)).
- [x] Deployed on BOATPI5 on 2026-12-12 as `recording-20261212` ([record](testing/2026-12-12-deployment.md)).
- [ ] Owner records about ten clips; collect them when asked.
- [ ] Upgrade item 3: AM audio variants (carrier tracking, leveler, optional noise reduction, synchronous AM) compared offline on those recordings, then by the owner's ear.
- [x] Upgrade item 4 (API/radio 0.9.0): FM de-emphasis for Marine VHF and Weather as a receiver setting, Off by default; tested offline with synthetic signals.
- [ ] Owner A/B listening to de-emphasis on a continuous weather channel, before it becomes the default.
- [ ] Upgrade items 5–7 (two-stage decimation, several channels from one capture, rolling log): discuss with the owner before any work.
- [ ] Add separately verified 8.33 kHz channel mapping and adjustable AM filters.
- [ ] Evaluate optional adjustable voice DNR with Off/A–B comparison and weak-speech evidence; noise blanker is a separate impulse-noise feature.
- [ ] Evaluate audio leveling controls separately from hardware RF AGC.
- [ ] FM broadcast tuning/presets/audio; stereo/RDS/HD separate extensions.
- [ ] AM broadcast with verified V3 path and independent presets; HD optional.
- [ ] HAM HF with actual USB/LSB/filter/fine-tune audio and sampling evidence.
- [ ] Sensor discovery/known-device views, then unknown-signal capture/replay/
  pulse/decoder comparisons and saved investigation profiles.
- [ ] ADS-B live targets/map/list; offline fallback and boat-GPS freshness;
  actual GPS integration separate from replay geometry.
- [ ] AIS backup reception; optional maps/exports accepted separately.
- [ ] Satellite manual capture/decode/gallery; scheduling optional afterward.
- [ ] NAVTEX: verify MF/HF path/antenna and regional stations, select decoder, then
  inbox/raw text/age/duplicates/filters, bounded storage and actual decoded messages.
- [ ] Weather Fax (HF): verify HF path/stations/offsets and decoder; bounded capture,
  chart gallery/correction/replay/provenance, then actual RF charts. Scheduling later.

## O — Operational gates for each selected release

- [ ] Measure CPU/memory/USB/temperature/I/O and navigation coexistence.
- [ ] Agree storage quotas; verify low-space/retention and bounded logs/captures.
- [ ] Test consistent backup/isolated restore, upgrades and image/schema rollback.
- [ ] Validate device/browser regression, WAN loss and USB recovery.
- [ ] Coordinate controlled host boot/recovery when appropriate; no unattended
  soak, reboot or hard power test is scheduled by this roadmap.
- [ ] Agree designated GPS and any AIS consumer contracts before enabling feeds.
- [ ] Later migrate the same HTTPS entry to the owner's existing internal CA.

The owner now confirms live CH 16 hiss through the speakers with squelch 0.
After the owner resumes, choose filter evaluation, remaining coverage refinement
or the next selected module. Marine VHF/CH 16 voice remains the early acceptance goal.
Private SANs, account, bindings and the first U.S. VHF pack are implemented.
Antenna measurements, GPS source, AIS endpoints and capture quotas remain at
their relevant milestone. Navigation inputs and SDR exports
remain disabled. See the handoff for actual completed work, not these future gates.
