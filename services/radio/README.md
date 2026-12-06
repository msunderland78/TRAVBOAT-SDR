# Receiver adapter boundary

No live receiver process is implemented or launched in the foundation release.
The API reports `not_configured` and rejects commands with HTTP 501 after
authentication/role/schema checks. Page navigation and preset storage never open
USB. The future supervisor consumes the typed command contract, serializes one
active owner and produces confirmed state/audio/telemetry with task epochs.

Follow R0 in the [implementation plan](../../docs/implementation-plan.md). Do not
turn this boundary into a simulated “receiving” state in the production UI.
