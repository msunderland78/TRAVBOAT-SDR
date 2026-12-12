# Claude review of TRAVBOAT-SDR — 2026-12-09

The owner asked Claude to review this project, and the SDR receiver design in
particular, and to explain how to choose RF gain for aircraft listening. This
folder records that review, the evidence behind it and a proposed upgrade plan.

**Status: the review itself changed nothing.** No application code, deployment,
receiver setting or BOATPI5 configuration was changed by it. Afterwards the owner
selected items 1–4 of the upgrade plan; items 1, 2 and 4 are built and deployed
on BOATPI5 as `voice-upgrade-20261209`. On 2026-12-12 the owner reported
listening results, approved recordings and started item 3. Current status is at
the top of
[CLAUDE-UPGRADE.md](CLAUDE-UPGRADE.md).

## What is here

| File | Purpose |
| --- | --- |
| [REVIEW.md](REVIEW.md) | Findings: what the receiver is, the gain and clipping guidance, why static gets through, the design review, housekeeping, and the second-pass verification. |
| [CLAUDE-UPGRADE.md](CLAUDE-UPGRADE.md) | The proposed upgrade plan: seven ranked changes, how each would be built and tested, and the decisions the owner still has to make. |
| [evidence/README.md](evidence/README.md) | The read-only BOATPI5 observations and the two offline simulation scripts with their saved output. |

## The short version

1. This is not SDR++. BOATPI5 runs the custom Python/NumPy receiver in
   `services/radio/`, which talks to the RTL-SDR driver directly.
2. Speaker loudness says nothing about RF gain: the audio leveler brings noise,
   weak signals and strong signals to the same volume. Use **Above local noise**.
3. The useful gain window is estimated at about 20–33 dB. More gain than that
   raises signal and noise together and uses up converter headroom.
4. Squelch at 3–4 dB opens on pure noise many times a minute. Use 6 for now.
5. The page does not show converter clipping, although the receiver measures it.
   Showing it, adding a gain sweep and fixing the squelch are the recommended
   first changes.

## How the review was done

- Read the handoff, the architecture decisions, the receiver and DSP source, the
  web page code and the Aircraft runbook.
- Read BOATPI5's published status files over SSH. The receiver was idle; nothing
  was tuned, started, stopped or restarted.
- Ran the repository's own `dsp.py` offline against synthetic 8-bit IQ to test
  specific suspicions. Simulation is not RF reception; see the limits in
  [REVIEW.md](REVIEW.md#limits-of-this-review).
- After the workstation finished downloading the repository from iCloud, checked
  every tracked file against Git and re-checked each claim. The results are in
  [REVIEW.md](REVIEW.md#second-pass-verification).

## Attribution used for Claude's commits

The owner asked that Claude's commits carry joint attribution in the same form
Codex uses (see the parent's `docs/operations/ai-attribution.md`):

- Author and committer: `CLAUDE <noreply@anthropic.com>`
- `AI-Generated-By: Anthropic Claude`
- `Co-authored-by: Matthew Sunderland <210285349+msunderland78@users.noreply.github.com>`
- `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`

The owner's trailer uses the same GitHub-linked address as the Codex commits, as
the parent policy specifies. `AGENTS.md` and `scripts/commit-ai.sh` still describe
Codex only; adding the Claude form there is an open owner decision listed in the
upgrade plan.

## Later scope addition — 2026-12-12

The owner separately requested NAVTEX and HF Weather Fax tabs. Their requirements,
research and temporary pages are tracked in the [project roadmap](../docs/roadmap.md)
and [format note](../docs/research/navtex-and-weather-fax.md). They do not change
this dated review or authorize upgrade items 5–7. Radio setup remains deferred.
