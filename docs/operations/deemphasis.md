# FM de-emphasis

Introduced in API/radio **0.9.0**. **Deployed on BOATPI5 on 2026-12-09** in
release `voice-upgrade-20261209`; see the [deployment record](../testing/2026-12-09-deployment.md). It is **Off** there, as on every start, and
nobody has listened to it. What was
tested: [2026-12-09 record](../testing/2026-12-09-deemphasis.md). This is item 4
of the [Claude upgrade plan](../../CLAUDE%20REVIEW/CLAUDE-UPGRADE.md).

## What it is

Marine VHF and weather transmitters boost the higher voice frequencies before
transmission (pre-emphasis, 6 dB per octave). A receiver is meant to reverse
that. FM reception adds hiss that grows with audio frequency, so reversing the
boost also lowers the hiss. Without it voices sound thin and hissy.

## Using it

On **Marine VHF** and **Marine Weather**, the receiver settings have **FM
de-emphasis** with Off and On. It is **Off by default**: the plan calls for the
owner to compare it by ear on a continuous weather channel before it becomes the
default. Choose On, then **Apply receiver settings**. The line under Apply shows
the applied state (*De-emphasis: On.* or *Off.*). Applying keeps the frequency
and the listening timer; audio reconnects briefly.

- The choice belongs to the receiver, like calibration: both FM pages open
  showing it, and it stays until it is changed or the radio service restarts.
  After a restart it is Off.
- **Aircraft Voice is AM and never uses it**; the setting is not shown there.
- A gain measurement ignores it.

Expect voices to sound slightly less bright and the hiss between and under them
to drop. The loudness of mid-range voice is unchanged.

## What it does

One stage after the FM discriminator: a 750-microsecond single-pole low-pass
(corner 212 Hz) at 48 kHz, with its gain set to one at 1 kHz. Measured response
relative to 1 kHz: +8.9 dB at 300 Hz, +5.5 dB at 500 Hz, −5.9 dB at 2 kHz and
−9.3 dB at 3 kHz. An ideal 6 dB per octave would be +10.5 dB at 300 Hz and
−9.5 dB at 3 kHz. The existing 250–3,400 Hz voice filter and the audio leveler
follow it unchanged.

## Sources

Found by web search on 2026-12-09 and read as search summaries, not in full:

- [ITU-R M.489-2](https://www.itu.int/rec/R-REC-M.489-2-199510-I/en), maritime
  VHF radiotelephony: only phase modulation, that is frequency modulation with
  6 dB per octave pre-emphasis, is used; deviation about ±5 kHz.
- Weather-radio transmitter specifications from two manufacturers state 6 dB per
  octave pre-emphasis and ±5 kHz deviation:
  [Nautel NG300](https://nautelnav.com/content/user_files/2023/05/NG300_ss_1.3.pdf)
  and [Contelec](https://contelec.com/weather-radio). No National Weather
  Service document stating the figure was found.

## Limits

- The benefit applies to signals strong enough for normal FM reception. On a
  signal near the noise the hiss is different in character and improves less.
- It is one fixed curve. It is not the 50 or 75 microsecond curve of broadcast
  FM, which belongs to the separate FM Radio page.
- Whether it sounds better on this antenna has not been judged by anyone.

## Deployment and rollback

Deployed in `voice-upgrade-20261209`; see [current release and rollback](README.md#current-release-and-rollback).
API and radio images both changed (one optional command field, one status
field, one page control). No stored file or database change. With the setting
Off the audio path is the same as before.
