# Roadmap

**2026-12-06:** research and implementation planning are complete. No application
or radio runtime is implemented. The owner's request for planning supersedes the
earlier research-only stop. The unused dongle is authorized for SDR setup/testing.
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

- [ ] Implement typed contracts, capability registry and all eleven stable routes.
- [ ] Build NGINX/API containers, responsive shell, shared player, local login,
  role enforcement, persistence and clearly marked unfinished features.
- [ ] Add synthetic/replay adapters; missing radio/decoder must not break the site.
- [ ] Validate ARM64 images, dependency licenses, Compose/NGINX and migrations.
- [ ] Deploy foundation on 9443 with parent-owned private bindings/certificate.
- [ ] Test actual certificate bypass, HTML audio and optional PCM/worklet on
  Mac/PC/tablet/iPhone browsers; record unsupported/unavailable device gates.
- [ ] Validate offline assets, restart, two-client behavior and all page layouts.

## R0 — Shared receiver foundation

- [ ] Record actual antenna/coax/filter/LNA, tuner/library/mode and regional targets.
- [ ] Release default DVB claim, establish scoped USB permission/mapping and
  rollback; no repeated permission request needed solely for this authorized work.
- [ ] Prove bounded acquisition, bias-tee-off settings, ownership, Stop, crash
  recovery and exact-device hotplug without disturbing navigation.
- [ ] Add shared live audio/FFT path for listening modules; measure load/loss.
- [ ] Verify HF/Q-branch sampling separately before AM/HF acceptance.

## M — Select modules independently

These checkboxes mean full applicable base capability acceptance, not just a
working page shell. Optional enhancements remain separately tracked per card.
The order is the owner's choice: VHF → AIS → Aircraft Voice → ADS-B is supported.
Marine Weather remains a priority; no preceding navigation tab must be completed.

- [ ] Home live status and bounded survey (separate capability gates).
- [ ] Marine VHF NFM/audio, CH 16 observation, channels and scan/seek/stop.
- [ ] Marine Weather continuous audio/channel comparison; SAME optional.
- [ ] Aircraft Voice AM, regional 25/8.33 mapping and scan/audio.
- [ ] FM broadcast tuning/presets/audio; stereo/RDS/HD separate extensions.
- [ ] AM broadcast with verified V3 path and independent presets; HD optional.
- [ ] HAM HF with actual USB/LSB/filter/fine-tune audio and sampling evidence.
- [ ] Sensor discovery/known-device views, then unknown-signal capture/replay/
  pulse/decoder comparisons and saved investigation profiles.
- [ ] ADS-B live targets/map/list; offline fallback and boat-GPS freshness;
  actual GPS integration separate from replay geometry.
- [ ] AIS backup reception; optional maps/exports accepted separately.
- [ ] Satellite manual capture/decode/gallery; scheduling optional afterward.

## O — Operational gates for each selected release

- [ ] Measure CPU/memory/USB/temperature/I/O and navigation coexistence.
- [ ] Agree storage quotas; verify low-space/retention and bounded logs/captures.
- [ ] Test consistent backup/isolated restore, upgrades and image/schema rollback.
- [ ] Validate device/browser regression, WAN loss and USB recovery.
- [ ] Coordinate controlled host boot/recovery when appropriate; no unattended
  soak, reboot or hard power test is scheduled by this roadmap.
- [ ] Agree designated GPS and any AIS consumer contracts before enabling feeds.
- [ ] Later migrate the same HTTPS entry to the owner's existing internal CA.

Next useful implementation milestone is F0/F1, the complete website foundation.
Exact private SANs/accounts/bindings, antennas, regional packs, GPS source, AIS
endpoints and quotas are resolved at their relevant milestone, not prerequisites
for drawing/building the entire structure. Navigation inputs and SDR exports
remain disabled. See the handoff for actual completed work, not these future gates.
