# Receiver and data services

Reserved for selected receiver control, demodulation/audio and decoder adapters.
No service code or dependencies are installed yet. Research established upstream
software before implementing DSP. Define one receiver owner, validated frequency
and mode controls, bounded scans, cancellation, device-loss handling and health.
Separate audio, spectrum and decoded-data interfaces; exports start disabled.

The [implementation plan](../docs/implementation-plan.md) proposes separate
`api`, `radio` and optional `jobs` packages/containers. Build contracts and
replay adapters first; missing optional decoders must not prevent API startup.
Native DSP/decoder children run under the exclusive receiver supervisor.
