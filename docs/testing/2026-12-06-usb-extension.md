# Aircraft whine after a cabling change — 2026-12-06

## Owner observations and physical setup

During guided aircraft listening the owner reported hearing aircraft before
changing the supplied telescopic antenna from horizontal to vertical, then
mainly controllers after the change. Each side was shortened to approximately
23 inches / 46 inches total. Returning to horizontal reportedly made the
controller clearer. The subsequent instruction was to compare the original
longer length; completion of that length change was not confirmed.

The owner then moved the SDR onto a USB extension and removed the SMA extension,
connecting it directly to the antenna. They reported a sustained high-pitched
sound, and explicitly distinguished it from the website's synthetic test tone.
Do not characterize that report as merely pressing the wrong playback button.

## Measurements

The selected receiver reappeared with its exact USB mapping and `usbfs` ownership.
It reports a 480 Mbit/s USB link. The recent kernel events show the owner's USB
disconnections; no additional reset/error appeared in the inspected 20-minute
window. API, gateway and receiver reported healthy. These observations do not
prove clean RF samples or reliable cable power/data transfer.

An 8-second capture directly from the receiver PCM socket, before MP3 encoding
or browser playback, at 119.100 MHz AM / gain 28 dB / squelch 0 contains strong
817 Hz harmonics. Dominant peaks are 1,634 Hz and 2,451 Hz, containing about 56%
and 25% of measured audio power within ±5 Hz respectively. The 817 Hz component
contains about 15%. This is distinct from the 440 Hz synthetic tone. The sample
rail metric is approximately 1.3%, with zero reported software queue drops;
that metric alone does not establish analog front-end overload.

A 4-second comparison at gain 0 dB produces essentially the same waveform
spectrum. A scoped receiver-container restart also leaves it unchanged in a
second 4-second capture at gain 28 dB. The resolver timer was stopped around
that restart and restored afterward. No API/gateway/navigation restart, driver,
image, network, certificate or account change was made. Each diagnostic task
was bounded and stopped afterward. Private PCM WAVs and summaries are under
`local/validation/usb-extension/`; the receiver is left idle.

## Requested comparison (before the next owner update)

The owner has been asked to restore the previous wiring: SDR directly into the
Pi, SMA extension to the horizontal antenna. Hold location and receiver settings
steady, then repeat the same short capture. This restores the known working
arrangement before isolating USB extension versus antenna/cable coupling.
Cause and recovery remain unconfirmed; do not install a notch filter to conceal
the tone or claim the USB extension is defective from these observations alone.


## Direct USB comparison and listening restoration

The owner removed the USB extension and plugged the SDR directly into BOATPI5.
They moved the Pi closer to the antenna, retaining the direct antenna connection;
the SMA extension is **still removed**. Thus this is not a complete restoration
of the earlier arrangement, and Pi placement changed along with the USB path.
The owner explicitly requested the next test.

The resolver mapped the reconnected selected device and the receiver returned
ready/idle with a new boot ID and a 480 Mbit/s link. A fresh 8-second PCM capture
used the same 119.100 MHz AM, gain 28 dB, squelch 0 settings. The dominant whine
is absent in that capture. For identical ±5 Hz analysis windows:

| Audio frequency | USB-extension capture: fraction of audio power | Direct USB capture: fraction of audio power |
| --- | --- | --- |
| 817 Hz | 14.632% | 0.402% |
| 1,634 Hz | 55.740% | 0.397% |
| 2,451 Hz | 24.965% | 0.220% |
| 3,268 Hz | 4.466% | 0.121% |

The sample-rail metric returned to 0.00000, with zero software queue drops.
These percentages compare concentration of audio energy, not calibrated RF SNR
or station intelligibility. Automatic audio leveling remains enabled. This
supports keeping the direct USB setup for current listening; it does not isolate
cable defects, power, interference coupling or hardware state as the mechanism.
No software/driver/image change was needed for this comparison.

After the bounded capture stopped, DCA Tower was explicitly restored at
119.100 MHz AM / gain 28 dB / squelch 0 on a 30-minute duration. Readback confirms
reception and unclipped sample metrics. The owner has been asked to join with
Listen live and confirm that the whine is gone through their speakers. No more
automatic tuning is needed while they listen. Raw results are
`whine-direct-usb.{wav,json}` and `comparison.json` in the existing private folder.

Final read-only health checks show five healthy containers and all seven checked
parent units/timers active. API/gateway and both navigation containers retain
the prior IDs, start times, image IDs and restart counts. Only the radio runtime
changed during the physical reconnections/scoped restart. Documentation checks
pass; no new software tests were needed because no implementation changed.
