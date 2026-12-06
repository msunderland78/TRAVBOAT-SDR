# Roadmap

## 0 — Initialize

- [x] Independent Git repository, README, AGENTS and folders.
- [x] Document V3, BOATPI5, receive-only scope and HTTPS 9443 requirement.
- [x] Catalog 12 design references and the local manufacturer PDF.
- [x] Add exclusions, scaffold checks and shared attribution/sync helpers.

## 1 — Inventory and choose the first proof

- [ ] Read-only BOATPI5/USB inventory: identity, driver, permissions, existing
  receiver processes, host capacity and whether port 9443 is available.
- [ ] Record antenna/filter/LNA arrangement and intended listening area.
- [ ] Review current RTL-SDR upstream drivers, demodulators and browser/audio
  options for ARM64, Ubuntu compatibility and licenses; pin selected versions.
- [ ] Define receiver ownership, host/container permission scope and rollback.
- [ ] Define SDR TLS/login/network boundaries with the parent.

## 2 — One complete listening path

- [ ] Bounded receive test with one suitable broadcast signal and measured load.
- [ ] Local web proof: status, direct tune, scan/stop and audio to the client.
- [ ] Apply the reference appearance and validate responsive layouts.
- [ ] Authenticated HTTPS 9443 with verified trust and explicit audio playback.
- [ ] Exercise disconnect, contention, restart, stale state and WAN loss.

## 3 — Expand reception and decoding

- [ ] Add verified regional band/channel plans, presets, squelch and sweeps.
- [ ] Prove each additional voice/broadcast/HF mode with suitable antennas.
- [ ] Evaluate AIS, sensor decoding, aircraft map and weather satellite work
  separately against current signals/services, decoder support and Pi capacity.
- [ ] Agree source/freshness/duplicate policy and test isolated exports before
  enabling any shared marine-data consumer. Keep Digital Yacht work distinct.

## 4 — Operations and acceptance

- [ ] Bound recordings/logs and test settings backup, restore and upgrades.
- [ ] Validate host boot/USB recovery and concurrency with existing workloads.
- [ ] Complete browser/device and routed access checks, then owner acceptance.

Next useful work: a bounded read-only host/receiver inventory followed by a
documented backend comparison. No installation, driver change, radio scan or
automatic background campaign is scheduled by this roadmap.
