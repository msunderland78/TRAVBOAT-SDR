# ADR 0001 — Independent V3 receiver application

- Status: accepted scope; implementation choices open
- Date: 2026-12-06
- Basis: owner initialization request and parent repository policy

## Decision

Initialize `TRAVBOAT-SDR` independently at `PROJECTS/SD-RADIO-AIS`, using Gitea
`https://gitea.sundesign.local:3500/sundema/TRAVBOAT-SDR.git`. The parent ignores
the entire application tree and records metadata without submodules.

Target the owner's RTL-SDR Blog V3 directly attached to BOATPI5, with a
receive-only browser application on HTTPS port 9443. Use the supplied pictures
as appearance/interaction references, with tuning, scanning, browser audio and
possible decoded-data exports. Preserve the actual V3 requirement despite the
V4 label in one picture. Shared infrastructure stays with the parent.

## Scope extension — 2026-12-12

The owner added NAVTEX maritime text and Weather Fax (HF radiofacsimile) as
separate destinations 12–13. Temporary pages and documentation are authorized;
radio configuration is deferred. See the [requirements](../requirements.md).
The V3, receive-only, single-owner and parent/child boundaries are unchanged.

## Consequences

The child needs its own exclusions, checks, source history and operations
records. Gitea is the push destination; the owner manages GitHub mirroring.
Existing host services remain unchanged. Backend/framework, audio transport,
container packaging, authentication, certificates and receiver permissions need
later evidence and decisions. This ADR does not claim working reception or a
deployed listener and does not authorize a transmitting integration.
