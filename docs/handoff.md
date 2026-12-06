# Session handoff

## Self-contained README and agent requirements — 2026-12-06

The owner pointed out that README/AGENTS did not spell out the website's
functional goals sufficiently. Both root documents now contain dedicated
numbered sections for all eleven pages, including purpose, controls, displayed
data, listening/decoding workflows and relevant open choices. README puts the
product behavior before development procedures; AGENTS records the same scope
as implementation obligations and completion criteria for future agents.

Shared sections cover visual/responsive behavior, scan/seek/stop, client audio,
one-receiver ownership, persistence, offline operation, stale/error states and
integration boundaries. Marine VHF/weather remain first priorities; HF,
unknown-device investigation, boat-relative ADS-B, backup AIS and satellite
capture/imagery retain the previously documented intent. The detailed picture
guide supplements these root requirements and must not become their only home.
Keep README, AGENTS and the guide aligned when functionality changes.

`make check` and whitespace checks pass, including all original reference hashes.
A focused review verifies exactly eleven numbered page sections in each root
document. This changes documentation only; no host/radio/service work occurred,
and the parent scope/registry require no change. The intended three-file change
is committed/synchronized in this child using the CODEX/Matthew policy; compare
HEAD with Gitea `main` for current synchronization. Next implementation work
remains receiver inventory/backend selection and the marine listening proof.

## Detailed website guide — 2026-12-06

The owner clarified the purpose of all eleven website pages and requested a
close image review/high-level build guide. [docs/website-guide.md](website-guide.md)
now records every supplied picture's layout, controls, fields and visible state,
plus proposed behavior where pictures are incomplete. All 12 JPEGs were viewed
again, including all four sensor views; the originals remain unchanged.

Preserve the owner's priorities and additions: Marine VHF and Marine Weather
first; Aircraft Voice plus separate FM/AM; actual HAM **HF** despite the picture's
VHF/UHF content; unknown-device discovery/troubleshooting as well as known-sensor
decoding; ADS-B mapping relative to received boat GPS; receive-only SDR AIS
backup to the dedicated transceiver and possible display/web exports; satellite
RF capture, decoding and imagery. AM and ADS-B lack dedicated pictures but are
fully included as proposed designs, not omitted features.

The guide distinguishes owner requirements, observed reference detail and build
proposals. It includes shared audio/receiver ownership, snapshot/live/stale/error
states, sensor capture/replay, GPS loss, offline maps, AIS duplicate/export policy
and satellite scheduling/storage questions. The V3 guide and rtl_433 upstream
documentation support limited feasibility notes; no backend/version is selected.
README, requirements, roadmap, instructions and integration notes point to the
guide. Parent scope/handoff are updated independently for GPS/AIS/priorities.

This is documentation-only work. No SSH, USB/radio tests, installations, running
website, host changes or feed enablement occurred. Child `make check` and
whitespace checks pass, including local links and all 13 original reference
hashes. A separate coverage check confirms exactly 11 numbered page sections
and direct image links to all 12 JPEGs. Parent `make check` passes, including its
four existing tests. No UI or hardware acceptance should be inferred.

The reviewed documentation is committed/pushed through the shared attribution
helper. Compare local HEAD with Gitea `main` for current synchronization; the
parent closeout records the verified child commit. GitHub mirroring is unchanged.

Next useful work remains the bounded host/receiver inventory and backend
comparison, now guided by the marine listening priorities and the complete page
requirements. This review does not start an automatic scan or test campaign.

## Initialization — 2026-12-06

The owner requested `/init`, README and folder/file structure for a new SDR
sub-project, with Git synchronization to `TRAVBOAT-SDR`. This milestone is a
source/documentation scaffold only. No website, receiver backend, decoder,
HTTPS 9443 listener or export exists yet. BOATPI5 was not accessed or changed.

The owner's hardware is an RTL-SDR Blog **V3**, directly attached to BOATPI5 by
USB. The parent previously verified Pi 5/ARM64, Ubuntu 26.04.1 and Docker/Compose;
the receiver's identity, driver, antenna and reception remain unverified here.
Preserve the working navigation bench and its paused task status.

## Repository and references

Independent branch `main`, Gitea origin:
`https://gitea.sundesign.local:3500/sundema/TRAVBOAT-SDR.git`.
The supplied remote advertised no refs before initialization. The parent retains
the same six project paths and ignores this whole tree; its radio metadata and
scope are updated separately. Owner-managed GitHub mirroring is unchanged.

Added README/AGENTS, requirements, integration boundaries, research sources,
scope ADR, roadmap, operations/testing locations, web/services/deployment/config
folders, exclusions, checks and attribution/sync helpers. The copied commit
helper retains CODEX author/committer, AI disclosure and Matthew co-author credit.

All 12 existing JPEGs were visually reviewed and preserved byte-for-byte for
tracking as owner-supplied references. Their V4 label/example hosts/readings do
not describe this V3 installation. The existing V3 PDF remains unchanged and
ignored, with a tracked catalog and checksum; it was not parsed/rendered.
`docs/reference-manifest.json` records all 13 source-file hashes.

## Validation and synchronization

Child `make check` passes: scaffold structure, JSON, local documentation links,
Git exclusions, all 13 reference hashes, shell syntax and whitespace. Parent
`make check` passes for all six registry entries plus its four existing tests.
No credentials were read or included in the source. These results do not imply
hardware/software acceptance.

The initialization commit is pushed after these checks and attribution review.
For the current synchronization state, compare `git rev-parse HEAD` with
`git ls-remote origin refs/heads/main`; the parent closeout also records the
verified child commit. Pushes target Gitea only.

## Next useful work

1. Re-read this handoff, README/AGENTS, parent handoff and Git status.
2. Perform a bounded read-only host/USB inventory, including whether port 9443
   is available; record antenna/filter/LNA arrangement and required radio bands.
3. Research current ARM64 backend/driver/audio options and licenses; document
   receiver arbitration and SDR TLS/access design with the parent.
4. Build and validate one receive-to-browser-audio path, then expand the UI and
   scanning/decoder features against the supplied pictures.

Runtime/framework, audio transport, authentication, device permissions, regional
plans, retention, decoder support and downstream transports remain open. No
automatic test campaign is scheduled. SDR exports and navigation inputs remain
disabled; the Digital Yacht hardware is a separate unresolved model/integration.
