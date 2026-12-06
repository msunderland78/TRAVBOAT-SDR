# Roadmap

**Owner checkpoint — 2026-12-06:** the requested SDR research is documented in
[research/README.md](research/README.md). Do not start implementation planning,
host inventory, installation or reception until the owner requests the next
task. The existing phases below remain a backlog, not a new implementation plan.

## Research completed before planning

- [x] Read the supplied quick start, SDR++, ADS-B, satellite and nrsc5 sources;
  correct the duplicated AIS link and record the Airspy/SDR# clarification.
- [x] Compare driver/DSP/browser roles, current source revisions, ARM64 evidence
  and licenses without choosing a deployment stack.
- [x] Document CH 16 as an early future goal, the U.S. marine channel table,
  regional differences and NOAA weather frequencies/service status.
- [x] Research aircraft AM and channel designators, FM/AM tuning and HD Radio.
- [x] Research AIS/OpenCPN boundaries, boat-relative ADS-B and Meteor LRPT,
  including NOAA APT retirement and actual evidence limits.

## 0 — Initialize

- [x] Independent Git repository, README, AGENTS and folders.
- [x] Document V3, BOATPI5, receive-only scope and HTTPS 9443 requirement.
- [x] Catalog 12 design references and the local manufacturer PDF.
- [x] Add exclusions, scaffold checks and shared attribution/sync helpers.
- [x] Closely review all 12 images and document all 11 website pages, including
  AM/ADS-B without pictures and the owner's priorities, in the
  [website feature guide](website-guide.md).

## 1 — Inventory and choose the first proof

- [ ] Read-only BOATPI5/USB inventory: identity, driver, permissions, existing
  receiver processes, host capacity and whether port 9443 is available.
- [ ] Record antenna/filter/LNA arrangement and intended listening area.
- [ ] Use the completed research to select and validate drivers, demodulators
  and browser/audio components; pin chosen versions and dependency licenses.
- [ ] Define receiver ownership, host/container permission scope and rollback.
- [ ] Define SDR TLS/login/network boundaries with the parent.
- [ ] Identify the future boat GPS source/transport and mapping requirements;
  use synthetic/replay position data for UI development before live integration.

## 2 — One complete listening path

- [ ] Bounded receive test with one suitable broadcast signal and measured load.
- [ ] Local web proof: status, direct tune, scan/stop and audio to the client.
- [ ] Prioritize working Marine VHF and Marine Weather pages and their verified
  regional channel plans after the basic listening proof.
- [ ] Apply the reference appearance and validate responsive layouts.
- [ ] Authenticated HTTPS 9443 with verified trust and explicit audio playback.
- [ ] Exercise disconnect, contention, restart, stale state and WAN loss.

## 3 — Expand reception and decoding

- [ ] Add verified regional band/channel plans, presets, squelch and sweeps.
- [ ] Add Aircraft Voice, separate FM and AM tuning, then actual HAM HF with
  suitable sampling, antenna, sideband/filter controls and fine tuning.
- [ ] Build Sensor Sniffer in stages: known-device views, unidentified signal
  survey/capture, replay/pulse/decoder investigation and saved troubleshooting profiles.
- [ ] Build ADS-B map/table with boat-relative position, missing/stale GPS,
  target age and an onboard-usable map strategy; prove geometry with replay.
- [ ] Prove receive-only AIS backup and its visible receiver availability,
  separate from the dedicated transceiver and optional downstream export.
- [ ] Prove satellite recording, decoding, image gallery and optional scheduling
  against current signals, antenna needs, receiver conflicts and Pi capacity.
- [ ] Agree source/freshness/duplicate policy and test isolated exports before
  enabling any shared marine-data consumer. Keep Digital Yacht work distinct.

## 4 — Operations and acceptance

- [ ] Bound recordings/logs and test settings backup, restore and upgrades.
- [ ] Validate host boot/USB recovery and concurrency with existing workloads.
- [ ] Complete browser/device and routed access checks, then owner acceptance.

Next useful work is the owner's review of the research. Implementation planning
is explicitly deferred to a subsequent request. No installation, driver change,
radio scan or automatic background campaign is scheduled by this roadmap.
