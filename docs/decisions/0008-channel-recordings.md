# ADR 0008: Explicit channel recordings for audio comparison

Accepted 2026-12-12 at the owner's request, as the first step of item 3 of the
[Claude upgrade plan](../../CLAUDE%20REVIEW/CLAUDE-UPGRADE.md). Implemented in
API/radio 0.10.0 and deployed on 2026-12-12 as `recording-20261212`; no real
signal has been recorded yet.

Item 3 changes aircraft AM audio: carrier tracking, leveling and optional noise
reduction. The repository's rule for noise reduction is that variants are judged
on identical input with weak-speech evidence. Synthetic tones in white noise
cannot show whether real weak speech is damaged, and live transmissions never
repeat. Until now the receiver stored no signal data at all.

## Decision

**Record the channel, not the capture and not the audio.** A recording holds the
48 kHz complex samples that the demodulator receives, after the channel filter,
as 32-bit floats, with the per-block squelch ratio, gate state and rail-hit
count in a JSON record beside them. Everything item 3 touches is downstream of
this point. The wide 1.5 MHz capture is 3 MB a second and could not be held in
the radio container's 256 MB for a look-back; audio would bake in the processing
being compared.

**Split the demodulator at the same point.** `NFM.audio_from_channel` takes
channel samples and the squelch ratio and returns audio. `process` calls it, and
an offline replay calls it with a recording. The split changed no output: PCM
and metrics were compared block for block against the deployed code.

**Hold a 30-second look-back in memory; store only on request.** Weak calls are
over before a button can be pressed. The look-back exists only for Aircraft
Voice on a single frequency, is cleared on every retune, Apply, Stop and timer
expiry, and reaches storage only through the explicit `record` command.

**Recording is passive.** `record` and `record_stop` pass the same
controller, revision and age checks as other commands but never transfer
control, retune, restart the device, change a setting, flush audio or extend the
listening timer. Every event that ends or changes reception ends the recording
and keeps what was captured, labelled as ended early.

**Bound it.** At most 60 seconds after the request, 512 MB for all recordings
and 1 GB left free on the disk; a request that could exceed these is refused.
Files are written under the radio state directory that the radio container
already owns. No new mount, permission, container, dependency or host change.

**No playback, download or delete on the page yet.** The page shows state, the
six newest recordings and storage used. Recordings are collected over SSH when
the owner asks. Clearing results stays separate from deleting saved evidence.

## Consequences

- The radio state directory now holds private signal data. It is never
  committed or uploaded.
- Storage fills after roughly 15 to 22 recordings and then needs collecting.
- Channel recordings cannot evaluate a noise blanker, a different channel
  filter, two-stage decimation or several channels at once; those need the wide
  capture and a separate decision.
- Marine VHF and Weather are not recordable. Extending `RECORD_MODULES` is a
  small change if FM audio work needs it.
