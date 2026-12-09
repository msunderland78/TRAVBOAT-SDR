# Weather-reference PPM calibration

The owner's [two SDR# photos](../../PPM%20Photos/README.md) show a weather signal
left of its expected center, then aligned, with a final 27 ppm setting on a
generic receiver. That is not a measured setting for BOATPI5. The Blog V3 has a
specified 1 ppm TCXO; start with zero and measure rather than copying 27.

## Using the view

1. Let the powered dongle stabilize for about 15 minutes. Use a strong, known
   weather carrier, hold it rather than scan, and use steady gain without clipping.
   WX5 is 162.450 MHz; WX1 is 162.550 MHz. Squelch only changes audio gating.
2. Open Marine Weather and Start reception, or take control explicitly if another
   browser owns it. Select **Spectrum & waterfall zoom → ±2.5 kHz**. Both plots
   zoom together. Use ±1 kHz for small offsets; use ±6/12/24 kHz if initially far off.
3. White center is the requested channel. Tap the stable carrier in the spectrum,
   or use **Find peak**, then inspect its position across several updates and
   quiet gaps in speech. Orange is the measurement marker. A speech sideband or
   interference peak must not be used as the reference. Find peak is not an
   automatic carrier detector or accuracy claim.
4. The marker reports measured Hz and ppm from the channel. With this driver,
   increasing correction moves the observed signal right. Approximate new setting:
   `applied_ppm - offset_hz / (channel_hz / 1e6)`. At WX5, 1 ppm is 162.45 Hz.
5. **Use marker as PPM draft** copies the rounded integer setting into the PPM
   field. It is enabled only on a held Weather task with fine data and a marker
   at least 10 dB above the median displayed bins. This threshold is a usability
   guard, not proof that the marker is a valid carrier.
6. **Apply receiver settings** (or **Take control & apply settings**) applies and
   saves it. Confirm the displayed driver readback, then remeasure after a few
   seconds. Compare another strong weather station. Keep the best integer setting;
   do not chase modulation or differences between transmitters.

The application supports integer PPM, so half a step at WX5 is about 81 Hz.
Finer marker readout helps inspection but does not create fractional correction.
Temperature, reference-transmitter accuracy and FFT windowing limit confidence.
Weather is a practical reference, not a traceable laboratory calibration.

## Display and persistence

API/radio 0.6.0 adds genuine 23.4375 Hz FFT spacing at spans up to ±24 kHz;
±48/96 kHz uses the original 1.5 kHz overview. The fine FFT uses 65,536 samples,
a Hann window and approximately 0.8-second power averaging, independently of
the demodulator's RF/audio filters. The browser still receives about one snapshot
per second, and retains at most two minutes/240 rows locally. It may miss short
bursts. Values are relative dBFS per FFT bin; fine-bin noise levels differ from
the overview. Adjust the color floor to make the desired signal visible.

Zoom, markers, peak finding, Pause and Clear do not tune RF. Pause applies to
waterfall history; the spectrum continues to show current data. Draft selection
does not send a command. Tuning/settings epochs clear history and markers.

Applied calibration belongs to the selected dongle, not a station or page.
Marine VHF, Weather and Aircraft defaults share it, including after a service
restart. The driver is configured when reception is explicitly started; boot
does not start an RF task. Existing open forms retain their drafts. Reload a
page to pick up a correction applied by another browser. Future decoder workers
must use the same preference; external SDR software needs its own setting.

The radio writes `/var/lib/travboat-sdr/radio-state/calibration.json`, mode 0600,
owned by its existing UID 10002. It contains schema version, selected serial and
integer PPM; no password. Save uses a flushed temporary file and atomic replace.
Back up this file together with the app SQLite backup, preserving owner/mode,
before replacing receivers or restoring state. A different serial or malformed
file produces a visible error and zero fallback. Apply a verified correction to
replace it. A save failure stops acquisition and retains the prior saved value.
No EEPROM or host driver setting changes.

Superseded on 2026-12-09 by `voice-upgrade-20261209`; see
[current release and rollback](README.md#current-release-and-rollback). The
calibration release was `/srv/travboat-sdr/releases/calibration-20261206`, with API and
radio image tags `calibration-20261206`. Protected
`/etc/travboat/sdr/{runtime.env,service.env}.before-calibration` retain the
previous API 0.5.3/radio 0.5.2 selection. Restore both selectors and use the parent
selected Compose procedure to recreate only API/radio; stop reception first.
Older software ignores the calibration file and starts at zero. Do not delete a
valid saved file during rollback. Gateway/navigation/network/access remain scoped
to their existing owners. [ADR 0006](../decisions/0006-fine-spectrum-and-calibration.md)
records the design; the [dated validation record](../testing/2026-12-06-calibration.md)
documents actual measurements. The final baseline is 0 ppm: WX5 aligns more
closely at +1 but WX1 aligns more closely at 0. This does not establish an exact
dongle-wide error. No large correction is indicated.

## Sources reviewed 2026-12-06

- [RTL-SDR Blog V3 datasheet](https://www.rtl-sdr.com/wp-content/uploads/2018/02/RTL-SDR-Blog-V3-Datasheet.pdf):
  TCXO specification; it does not prove the current receiver's error.
- [RTL-SDR for Linux quick-start guide](https://ranous.wordpress.com/wp-content/uploads/2020/05/rtl-sdr4linux_quickstartguidev20.pdf):
  weather-channel reference, warm-up and clock correction workflow.
- [Pinned Blog driver source](https://github.com/rtlsdrblog/rtl-sdr-blog/blob/67d4a4ed54e964be128a69c05bf95625a16c52d2/src/librtlsdr.c):
  frequency correction affects sampling and corrected tuner clock; changing it
  retunes the device. Sign is additionally checked by a live small-step test.
- [SDR# guide](https://www.rtl-sdr.com/sdrsharp-users-guide/): TCXO receivers may
  need no correction; software-specific controls differ from this application.

## Automated sample-clock check

`rtl_test -p` is already installed in the radio image. It measures delivered
sample rate against BOATPI5's Linux clock using the device test pattern; it does
not measure a weather carrier or automatically save correction. Use it as a
cross-check, especially for large errors. Integer output, host-clock uncertainty
and USB timing limit its usefulness for choosing 0 versus +1 ppm. Read
[the investigation and bounded trial](../research/automated-clock-calibration.md)
before running it: it needs exclusive USB ownership and interrupts listening.
The research used only help/status/linkage/source reads; no PPM benchmark ran.
