# TRAVBOAT-SDR

Receive-only radio and decoding for TRAVBOAT, using an **RTL-SDR Blog V3 USB
dongle connected directly to BOATPI5**. The goal is an interactive website at
**`https://<BOATPI5-host>:9443/`** that follows the supplied
[Website-Pictures](Website-Pictures/README.md), tunes and scans supported radio
bands, plays received audio through the browser device's speakers, and can
eventually share decoded AIS or other data with agreed consumers.

**Status: repository scaffold and website feature guide, 2026-12-06.** No SDR
software, website, HTTPS listener, decoder or radio integration has been deployed
by this project.
The owner reports the V3 is attached; USB identity and reception are unverified.
BOATPI5 is the existing Raspberry Pi 5 with 16 GB RAM, Ubuntu Server 26.04 and
Docker/Compose. The parent has a prior host inventory; this initialization did
not access or change BOATPI5.

Gitea: <https://gitea.sundesign.local:3500/sundema/TRAVBOAT-SDR.git>

This is an independent repository at `PROJECTS/SD-RADIO-AIS`, registry ID `radio`,
inside `TRAVBOAT-OVERALL` two directories above. Gitea is authoritative and the
owner manages its GitHub mirror. The parent ignores `PROJECTS/`; this is not a
submodule. Proposed parent portal route: `/radio/`; that route is not deployed.

## Start here

Read [AGENTS.md](AGENTS.md), the [handoff](docs/handoff.md),
[website feature guide](docs/website-guide.md),
[requirements](docs/requirements.md) and [roadmap](docs/roadmap.md).
The guide reviews all 12 pictures and covers all 11 destinations, including
proposed AM and ADS-B map layouts where dedicated pictures were not supplied.
Git, Python 3.9+ and Bash are sufficient for the scaffold checks; Make is optional.

```sh
make check
# Equivalent without Make:
python3 scripts/check.py
bash -n scripts/commit-ai.sh scripts/sync.sh
```

There is no application install/build/run command yet. Runtime selection comes
after a bounded host/receiver inventory and current ARM64/software research.
Do not treat the reference screenshots' sample hosts, V4 label, frequencies,
decoded values or installed versions as this boat's configuration.

## Intended behavior

- Responsive dark interface with band tabs, large frequency display, presets,
  direct tuning, scan/seek/stop, squelch, signal/spectrum views and activity.
- Received audio delivered to each listening browser, including an explicit
  Play action where required by browser playback policies.
- Marine VHF and marine weather are the first operational priorities. Aircraft
  voice, separate FM/AM pages and HAM **HF** reception follow, subject to V3,
  antenna, mode and regional band-plan verification.
- Sensor Sniffer supports unknown-signal discovery, capture/replay, decoding
  investigation and troubleshooting as well as known-device display.
- ADS-B aircraft mapping uses the boat's received GPS position; its source and
  transport remain open. SDR AIS is receive-only backup to the dedicated AIS
  transceiver, with optional exports to agreed displays/websites.
- Weather Satellites receives and records RF data, decodes it and displays
  imagery, with optional scheduled capture. Decoder support is still unverified.
- One physical receiver with explicit ownership and interruption rules.
  Browsers may share the same stream; independent tuning across bands is not
  promised. Core onboard operation must work without WAN access.

The dongle does not transmit radio signals. The separate Digital Yacht
`AIS-6000` / likely `AIT6000` hardware remains a distinct parent scope with model
confirmation pending. No transmitting feature or transponder configuration is
part of this scaffold. See [integration](docs/integration.md).

## Layout

```text
AGENTS.md               Instructions, ownership and Git attribution
config/                 Placeholder settings; no live credentials
deployment/             Future Compose and SDR-specific deployment work
docs/                   Requirements, sources, roadmap and session handoff
  decisions/            Accepted scope and future architecture decisions
  operations/           Future inventory, deployment and recovery records
  testing/              Validation evidence and acceptance boundaries
services/               Future receiver control, audio and decoder code
web/                    Future browser interface and assets
tests/                  Future focused software/replay tests
scripts/                Scaffold checks, commit and sync helpers
Website-Pictures/       12 unchanged owner-supplied design references
DOCUMENTS/              Local manufacturer manuals; tracked catalog only
local/ secrets/ certs/   Ignored installation details and credentials
data/ logs/ backups/    Ignored captures, runtime state and backups
```

## Git and private material

Track source, documentation, safe configuration examples and the supplied design
pictures. Keep credentials, private configuration, certificates, captures,
recordings, logs and source manuals out of Git. The local V3 PDF is preserved
and cataloged with its checksum; it is not included in the GitHub-bound source.
Reference images remain owner-supplied material, not Codex-generated artwork.
No project license has been selected; upstream material retains its own terms.

Never source or print `../../GLOBAL.env`, or pass it wholesale to a container
or browser build. Read only needed keys as data through protected tooling.
Preserve SSH host-key and TLS certificate verification.

After reviewing and staging intended work:

```sh
bash scripts/commit-ai.sh -m "Describe the completed change"
git log -1 --format=fuller
make sync
git ls-remote origin refs/heads/main
```

Codex work uses `CODEX <noreply@openai.com>` as author and committer,
`AI-Generated-By: OpenAI Codex`, and
`Co-authored-by: Matthew Sunderland <210285349+msunderland78@users.noreply.github.com>`.
The helper preserves the owner's Git configuration. Sync requires a clean
worktree and independently supplied Gitea credentials; it never force-pushes.
Consult the parent's `docs/operations/git-and-secrets.md` if access fails.
