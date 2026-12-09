# Review findings — 2026-12-09

Reviewer: Claude (Anthropic), at the owner's request. Release reviewed:
`calibration-20261206`, API/radio 0.6.0, Git commit `6c4baf5`.

The owner asked two things: review the project and the SDR design and recommend
improvements; and explain how to choose RF gain for aircraft listening, what
clipping is, and whether everything is being done to filter out static.

Nothing was changed on BOATPI5 or in the application. The receiver was idle
(stopped by the operator at 16:25 EST) when its status was read at 16:36 EST.

## What this system is

It is not SDR++. BOATPI5 runs a custom receiver from this repository: a Python
program using NumPy/SciPy that talks directly to the pinned RTL-SDR Blog driver.
SDR++ appears only in the research notes as software that was considered and not
adopted for the website.

The signal path for the three voice pages:

| Stage | What it does |
| --- | --- |
| RTL-SDR Blog V3 | 8-bit I/Q at 1.536 million samples a second, tuned 384 kHz above the wanted carrier so the dongle's centre spike stays off the channel |
| Digital shift | Moves the wanted carrier to the centre |
| Channel filter | 2,049 taps for AM (8 kHz wide) or 1,025 taps for NFM (16 kHz wide), reducing to 48 kHz |
| Demodulator | AM: envelope, normalised to the carrier level in each 21 ms block. NFM: phase discriminator |
| Voice filter | 250–3,400 Hz, then reduction to 24 kHz |
| Audio leveler | Raises or lowers audio toward one target loudness, up to 6 times |
| Squelch gate | Opens when the channel is the selected number of dB above nearby noise |
| Limiter | Hard limit at 0.9 of full scale |
| API | One FFmpeg MP3 encoder at 64 kbit/s, shared by up to four browsers |

Source: [dsp.py](../services/radio/sdr_radio/dsp.py),
[device.py](../services/radio/sdr_radio/device.py),
[live.py](../services/radio/sdr_radio/live.py).

## Gain and clipping

### Loudness tells you nothing here

The repository's AM code was run offline with synthetic signals. The audio
leveler brings everything to the same volume, including pure noise:

| Signal above noise | Speaker level | Voice vs. hiss |
| --- | --- | --- |
| none (noise only) | −16.5 dBFS | n/a |
| 6 dB | −16.3 dBFS | +1 dB |
| 15 dB | −16.1 dBFS | +10 dB |
| 27 dB (the tower) | −16.0 dBFS | +22 dB |

A "faint" aircraft is therefore a voice buried in equally loud hiss. Turning RF
gain up raises both together. Use the page's **Above local noise** number, not
your ears. The Aircraft runbook already warns not to tune gain by loudness; this
table shows why.

### What clipping is

Clipping means the total of everything the dongle hears exceeds its 8-bit
converter, not just the channel being listened to. The receiver measures it on
every block (`clipped_fraction`: the share of samples at the top or bottom
rail), but the web page never displays it. That is why it cannot be seen today.

### The numbers from this receiver

Read from the receiver's own activity log at 119.100 MHz, gain 19.7 dB, with the
FM filter and ferrites fitted:

| Reading | Value |
| --- | --- |
| Quiet channel (nobody transmitting) | −60.5 dBFS |
| Converter's own floor in an 8 kHz channel (calculated, then confirmed by simulation) | about −73 dBFS |
| Quiet channel above the converter floor | about 12 dB |
| Tower transmitting | −30 to −36 dBFS, 25–29 dB above noise |

With the quiet channel 12 dB above the converter floor, the converter adds only
about a quarter of a decibel of noise. The receiver is already past the point
where more gain helps on that account.

**Estimate:** the useful window is about 20–33 dB, and above roughly 37–40 dB the
tower itself starts hitting the rails. This is extrapolated from recorded
snapshots, not from a measured sweep. A sweep is the first item in the
[upgrade plan](CLAUDE-UPGRADE.md).

### Finding the best gain by hand

1. Set squelch to 0 and tune DCA ATIS 132.650, which transmits continuously.
2. Step the gain up, pressing Apply each time, and watch **Above local noise**
   for about 10 seconds per step (it jitters by about 2 dB either way).
3. When it stops rising, go back one step. That is the gain to use.

### Faint aircraft on the ground

This is mostly line of sight. No gain setting fixes a blocked path; antenna
height and a window facing the airport do. If the telescopic elements are still
extended 3–4 ft each, shorten each to about 56–60 cm (22–24 in) for the aircraft
band. At 3–4 ft they sit closer to FM-broadcast resonance.

## Static

Not everything is being done.

- **Squelch at 3–4 dB opens on pure noise.** The setting at the time of the
  review was 3. In simulation the gate false-opens 104 times a minute at 3 dB,
  22 at 4, 2 at 5 and 0.5 at 6. BOATPI5's activity log shows the same thing:
  entries of 3.1–4.0 dB "above noise" on an empty channel at −60.5 dBFS.
- **Set squelch to 6 for now.** The cost is that a steady signal only 6 dB above
  noise is muted about 30% of the time.
- **There is no noise reduction or noise blanker.** Both are recorded as future
  work in the roadmap and the Aircraft runbook.
- **Marine and weather FM have no de-emphasis**, so they are hissier than they
  need to be.

The cause of the squelch behaviour is the detector, not the threshold: it
measures the last 1.3 ms of each 21 ms block, so its reading swings by several
decibels on noise alone, and the gate has no hysteresis or hold time.

| Steady weak carrier | Squelch 3 | Squelch 4 | Squelch 6 |
| --- | --- | --- | --- |
| 3 dB above noise | muted 18% | muted 36% | muted 77% |
| 6 dB above noise | muted 1% | muted 5% | muted 31% |
| 8 dB above noise | muted 0% | muted 0.5% | muted 6% |
| 10 dB above noise | muted 0% | muted 0% | muted 0.3% |

## Design review

The foundation is solid:

- The radio container has no network, no Linux capabilities and access to one
  exact USB device.
- One owner controls the dongle, with explicit take-over, and every listening
  session is time-bounded.
- The driver is pinned by checksum with the bias tee locked off.
- Tuning 384 kHz off-centre keeps the dongle's centre spike off the channel.
- The channel filters measure well: AM is −1.6 dB at 3.4 kHz and −26 dB at
  5 kHz; NFM is flat to 5 kHz and −26 dB at 10 kHz.

What to change, in order. Each item is expanded in the
[upgrade plan](CLAUDE-UPGRADE.md).

1. **Show converter headroom and clipping on the page**, and add a one-minute
   "find best gain" sweep.
2. **Fix the squelch**: average the detector, add hysteresis and a short hold
   time. Then 3 dB works without chatter.
3. **Improve AM audio**: track the carrier smoothly instead of per 21 ms block,
   stop the leveler raising noise to full volume between calls, and add optional
   noise reduction.
4. **Add FM de-emphasis** for marine and weather.
5. **Decimate in two stages.** The radio process averaged about 47% of a core on
   the day of the review. See the correction under
   [second-pass verification](#second-pass-verification) for the expected saving.
6. **Demodulate several channels from one capture.** Tower, departure and
   approach (118.950, 119.100, 119.850 MHz) fit in one capture, as do AIS plus
   all seven weather channels. That gives instant scanning and a CH 16 priority
   watch.
7. **Keep a rolling log of gain and levels.** Today only the latest half second
   survives.

## Housekeeping

- The documents still said the FM filter was not installed. The owner reports a
  Flamingo+ FM v2 broadcast-FM bandstop filter is now fitted, with ferrite chokes
  on several cables including the antenna's SMA lead. The with/without comparison
  at matched settings that the repository asks for has not been done.
- `RSP1B SDRplay/` was untracked and holds a 159 MB archive and an installer.
  The owner has since said it is reference material for an optional future SDR
  and can otherwise be ignored. It was not reviewed. Later the same day the
  owner decided to track the folder except the SDRconnect archive, which is
  Git-ignored; see its [catalog](../RSP1B%20SDRplay/README.md). Before
  publishing, the files were scanned for credentials and private addresses only.
- Wi-Fi on BOATPI5 read −74 dBm upstairs (one reading). That is marginal and can
  cause audio stutter.
- The project's `.venv` on this Mac points at a Python 3.14 that is not
  installed here, so `make test` does not run on this workstation until the
  environment is rebuilt.

Smaller observations, not part of the ranked list:

- The command audit log records an "Audio epoch changed" rejection after almost
  every command, because the audio adapter reconnects with the previous epoch.
  It is harmless but clutters the log.
- One empty temporary file from 6 December is left in the radio state directory.
- BOATPI5 was healthy when read: 48.5 °C, no under-voltage alarm, the dongle on
  a USB 2 port at 480 Mbit/s and zero software queue drops.

## Second-pass verification

The first pass was written while the workstation was still downloading the
repository from iCloud. After the download finished, every claim was checked
again. The guidance above is unchanged; one expected saving was overstated and
is corrected below.

| Claim | How it was re-checked | Result |
| --- | --- | --- |
| The files read were complete | Every one of the 122 tracked files hashed and compared with Git; no undownloaded files remain; `git fsck` clean; no iCloud conflict copies | Confirmed |
| It is not SDR++ | Source and decision records | Confirmed |
| Loudness is the same for noise and signal | Simulation re-run with the same seed | Identical output |
| Converter floor is about −73 dBFS in 8 kHz | Simulated the rounding error directly through the AM channel filter | −73.1 dBFS; textbook value −72.8 |
| Today's levels at 119.100 MHz | Compared with the 6 December private validation records | Consistent: tower −18.1 dBFS at 32.8 dB then, −30 to −36 dBFS at 19.7 dB now, a 13 dB gain difference |
| Rails are reached at roughly 37–40 dB | Recalculated from the 6 December records: tower −18.1 dBFS at 32.8 dB, quiet channel −45.5 to −47.2 dBFS at 28 dB | Supported. With today's lower noise the margin is a few dB larger |
| Clipping is not shown on the page | Searched the web and API code | Confirmed: computed in `dsp.py`, never displayed |
| Squelch false-opens on noise | Second simulation with a different random seed | 111, 26.5 and 0.5 times a minute at 3, 4 and 6 dB; consistent with the first run |
| The proposed squelch fix lets 3 dB work | Prototype of the averaged detector with hysteresis and hold | No false opens in 120 s; a carrier 3–8 dB above noise is never muted; opens in 21–85 ms |
| No noise reduction, blanker or FM de-emphasis | Source and runbooks | Confirmed |
| Filter responses | Recomputed from the filter definitions | Confirmed |
| Several channels fit one capture | 118.950–119.850 MHz spans 900 kHz; AIS to the top weather channel spans 575 kHz; the capture is 1,536 kHz | Confirmed |
| **Two-stage decimation saves CPU "several-fold"** | Timed the current filter against two two-stage versions with the same response | **Overstated.** See below |

**Correction.** The first-pass summary said two-stage decimation would cut the
radio's CPU use "several-fold". Measured on the review workstation, the channel
filter is about 82% of the receiver's processing time. Replacing it with a
two-stage filter of the same response cuts the filter's time by 3.3 to 5.4 times
and the whole receiver's by 2.3 to 3.0 times, depending on how lean the first
stage is. The recommendation stands; the expected saving is a half to two-thirds
of the radio's CPU rather than "several-fold", and it has to be measured on
BOATPI5.

Additional observations from the second pass. These do not change the guidance.

- Under automatic tuner gain on the day of the review, the weather comparison
  recorded WX5 at −5.9 dBFS and WX1 at −6.0 dBFS in-channel. Two carriers at
  about half of full scale each leave no converter headroom. Rail hits are likely
  but were not recorded in that comparison. This strengthens item 1.
- The only recorded clipping is from the 6 December USB-extension incident:
  about 1.3% of samples at the rails at manual gain 28 dB, unchanged at 0 dB,
  returning to zero on direct USB. Clipping that does not move with gain points
  to interference entering after the tuner, which is what that incident's note
  concluded.
- The quiet-channel level, converted to the same gain, differs by more than
  10 dB between recorded sessions. The antenna position, orientation, filter and
  ferrites all changed between those sessions, so they cannot be compared
  directly. It does indicate that the surroundings and antenna set the noise
  floor, not the gain setting.

## Limits of this review

- No gain sweep was run on the real receiver. The 20–33 dB window is an estimate.
- The simulations use synthetic tones and white noise. They show how the code
  behaves, not how real aircraft speech sounds through it.
- The BOATPI5 numbers are single readings from one afternoon.
- The simulations ran on Python 3.11 with NumPy 2.4.6 and SciPy 1.17.1, not the
  pinned Python 3.14, NumPy 2.5.5 and SciPy 1.18.1.
- The with/without comparison of the FM filter has not been done, so its effect
  is not established.
- Codex's existing test suite was not run, because the Python environment on
  this workstation is incomplete.
