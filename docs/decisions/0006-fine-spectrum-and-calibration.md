# ADR 0006: Fine spectrum and receiver calibration

Accepted 2026-12-06 for the owner's weather-reference calibration request.

The original 1.5 kHz spectrum display cannot measure small clock errors: at
162.450 MHz, 1 ppm is 162.45 Hz. The owner's two SDR# screenshots illustrate
aligning a carrier but do not establish a correction for this Blog V3.

Add a separate 65,536-sample Hann FFT to the existing translated, pre-filter IQ
path at 1.536 Msamples/s. Publish 2,049 bins covering ±24 kHz at 23.4375 Hz
spacing, with approximately 0.8 seconds of power averaging. Compute about
11.7 transforms/second; retain the existing approximately 1 Hz browser snapshot
delivery, bounded local history and coarse ±96 kHz overview. This is real
additional sample resolution, not interpolation of the old display. FFT bin
spacing is not an absolute frequency-accuracy guarantee.

Use shared spectrum/waterfall zoom down to ±1 kHz, a local marker and an explicit
weather-only action that copies a suggested integer PPM into the settings draft.
Peak finding is only a positioning aid: FM speech sidebands, interference and
transmitter offset can mislead it. Only the existing authorized Start/Apply
command may change the receiver. Preserve arbitration, freshness, timers,
confirmed readback, demodulation, gain, filtering and audio behavior.

Persist successfully applied PPM in a protected, atomic, receiver-serial-bound
`calibration.json` alongside radio status. Reuse it across current voice modules
and service restarts; never write EEPROM. Missing files mean zero; invalid or
mismatched files produce a visible error and zero fallback. A failed save stops
acquisition and retains the previous saved value. Omitted API PPM inherits this
setting. Future decoders must explicitly integrate the shared calibration;
external SDR applications do not automatically read this application's file.

The parent continues to own service selectors and the USB boundary. No additional
container, device owner, host permission, network service or dependency is needed.
Resource use, sample drops, status size, live browser rendering and an actual
small PPM step must be checked on BOATPI5. Keep the previous images/selectors for
rollback. See [operations and sources](../operations/calibration.md).
