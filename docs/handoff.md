# Session handoff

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
