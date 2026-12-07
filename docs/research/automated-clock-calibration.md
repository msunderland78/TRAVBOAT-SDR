# Automated clock checks: rtl_test and RF references

Investigated 2026-12-06 after the owner's question about `rtl_test -p`.
**Recommendation:** use it as a bounded sample-clock/USB diagnostic and an
independent check for a large error. Do not automatically copy its result into
our saved PPM, especially when deciding between 0 and +1 on a Blog V3 TCXO.
This investigation did not interrupt the active weather reception or run a
device-owning benchmark. Current software correction remains 0 ppm.

## What the installed utility measures

Our pinned [Blog source](https://github.com/rtlsdrblog/rtl-sdr-blog/blob/67d4a4ed54e964be128a69c05bf95625a16c52d2/src/rtl_test.c)
enables the RTL2832 counter test pattern, counts delivered complex samples, and
times callbacks with Linux `CLOCK_MONOTONIC`. It estimates
`1e6 × (measured_sample_rate / requested_sample_rate − 1)`.

It reports the most recent interval and a cumulative estimate, rounded to integer
PPM. `-p60` means a report about every 60 seconds, **not** a 60 ppm correction or
a 60-second overall run. The default interval is 10 seconds. Attach the interval
to `-p`; it is an optional GNU getopt argument. Do not use `-S`: synchronous
mode bypasses the callback that produces PPM reports. `-t` is an E4000 tuner
benchmark and does not apply to our R820T/R820T2 family.

No received station or antenna reference is needed in this counter-pattern mode.
It does not decode speech, measure an RF carrier center, apply frequency
correction, write EEPROM or read the website's saved calibration. Positive output
means samples arrived faster than nominal relative to the computer's clock.
This sign is different from describing a carrier as left/right of a plot.

## Accuracy and interpretation

The comparison includes two clocks: the dongle's sample clock and the Pi's time
reference. `CLOCK_MONOTONIC` avoids wall-clock jumps, but Linux explicitly allows
NTP/adjtime frequency adjustments to affect it. A container shares the host's
clock and does not supply a more accurate reference. Replacing it with
`CLOCK_MONOTONIC_RAW` would remove discipline, not establish absolute accuracy.
[Linux clock documentation](https://man7.org/linux/man-pages/man3/clock_gettime.3.html).

USB buffering, callback scheduling, lost samples and endpoint timing contribute
error. Longer cumulative windows reduce some endpoint jitter; they do not remove
a systematic reference-clock error. As an illustrative calculation, 1 ms of
endpoint error over 60 seconds corresponds to about 16.7 ppm; over 600 seconds,
about 1.67 ppm. These are examples, not measured jitter on BOATPI5. Fast changes
in the interval PPM output cannot automatically be called oscillator drift.

A published Raspberry Pi comparison found that `rtl_test` took minutes to
converge for a large-error receiver and disagreed substantially with RF-reference
methods on a TCXO receiver. Its results are evidence of method limitations, not
a prediction of this Pi's error. It also compares GSM- and LTE-based estimators.
[LTESS-track evaluation, sections 4.2–4.4](https://www.lenders.ch/publications/conferences/WINTECH17.pdf).

The V3's shared reference clock makes sample-rate error relevant to oscillator
calibration, but RF tuning also involves its synthesizer and the reference
transmitter. Thus this check cannot by itself explain the WX5/WX1 difference
from our [live tests](../testing/2026-12-06-calibration.md). The manufacturer
specifies a 1 ppm TCXO; integer output and reference-clock uncertainty matter
at that scale. [V3 datasheet](https://www.rtl-sdr.com/wp-content/uploads/2018/02/RTL-SDR-Blog-V3-Datasheet.pdf).

## Read-only BOATPI5 findings

- `/opt/rtlsdr/bin/rtl_test -h` executes inside the existing ARM64 radio image.
  Its help exits with status 1 by design, before a device open. No installation
  or separate host driver is needed.
- `ldd` resolves `librtlsdr.so.0` to `/opt/rtlsdr/lib/librtlsdr.so.0`, our existing
  pinned/bias-tee-off library. The archived upstream source hash matches
  `dd9d8e8ca28725b7466fc267e3ff4b2b40fbb38a0fb33ffbcf81a72fe79876b9`.
  The deployed binary hash is
  `c41a5f567831e5b6cd39afaa65de53e1c3015f5762f85bdfc89327f2d5e97e00`.
- NTP was enabled and synchronized; chrony reported normal leap status, stratum
  3, residual frequency +0.009 ppm and **1.032 ppm skew** at this observation.
  Skew is chrony's estimated frequency-error bound, not measured SDR error or a
  guaranteed total uncertainty bound for the benchmark. Its 1.532 ppm “fast”
  frequency describes the host clock's estimated uncorrected rate, which chrony
  compensates; do not add that number to SDR PPM.
- The host clocksource was `arch_sys_counter`. No time-service settings changed.
- WX5 162.450 MHz remained active, manual gain 28 dB, open squelch, saved PPM 0,
  with zero software queue drops at the snapshot. Only existing status, time
  service reports, binary help/linkage and archived source were read.

Field definitions: [chronyc tracking](https://chrony-project.org/doc/latest/chronyc.html#tracking).
Raw observations stay ignored in `local/validation/rtl-test/`; they contain no
new PPM measurement. The archive required a root read inside the container;
that read did not change its permissions, process user or USB owner.

Source-review caveat: the pinned startup-discard comment describes five seconds,
but its comparison appears inverted: after storing a future timestamp, the next
ordinary callback can immediately advance to measurement. Do not rely on that
code for thermal stabilization. This is a source finding, not a measured startup
effect or a patch applied to our runtime.

## Concrete bounded trial for a later diagnostic session

1. Record current owner/task/settings/remaining time and saved PPM; record
   `chronyc tracking` and selected time-source health. Allow warm-up with the
   dongle powered, and record actual elapsed time. Do not alter chrony to make
   the SDR measurement look stable.
2. End the listening task deliberately. Stop the parent resolver timer before
   stopping the radio container: website Stop alone leaves its USB handle open.
   Only one process may own this dongle. The website and navigation can remain
   available, but SDR audio and live plots are interrupted during the test.
3. Use the existing pinned radio image in a temporary container, with the same
   exact device node/group and UID, network disabled, read-only root, dropped
   capabilities and resource bounds. Do not mount all of `/dev/bus/usb` or give
   the website Docker access. Select the protected receiver serial explicitly.
4. The intended **inside-container command**, after exclusive ownership is
   established, is:

   ```sh
   timeout --signal=INT --kill-after=5s 610s \
     /opt/rtlsdr/bin/rtl_test -d '<selected-receiver-serial>' -s 1536000 -p60
   ```

   This is a procedure/template, not a command to run in the active receiver
   container. Capture stdout/stderr with timestamps to bounded protected storage.
   Timeout status 124 is an expected deadline outcome; inspect shutdown and loss
   messages rather than treating the return code alone as a passed measurement.
5. Observe current and cumulative reports for roughly ten minutes, together
   with time-reference health. Stop on USB/library failure; reject calibration
   conclusions if loss occurs or results fail to stabilize. A minimum-loss
   counter report is not proof that every possible USB loss was detected.
6. In guaranteed cleanup, stop/remove the temporary process/container, restore
   the original radio and resolver timer, verify healthy idle state and retained
   calibration, and verify normal IQ reception after an explicit Start. Keep
   the prior PPM; log the result as an estimate. Compare RF references before
   choosing any new correction. Do not resume an unattended task automatically.

No ten-minute run, cleanup/recovery trial or new calibration was performed in
this research task. The existing app release remains `calibration-20261206`.

## Other automated approaches

| Approach | Reference and fit |
| --- | --- |
| Existing weather spectrum | Immediately usable on this receiver; inspect a stable carrier, account for modulation/transmitter offset, compare stations |
| `rtl_test -p60` | Already installed; station-independent sample-rate check against host time; useful corroboration for a large error, weak authority for sub-ppm decisions |
| [kalibrate-rtl](https://github.com/steve-m/kalibrate-rtl) | Uses GSM base-station frequency-correction bursts; requires an actually receivable supported GSM service, not an assumed local carrier |
| [LTE-Cell-Scanner](https://github.com/JiaoXianjun/LTE-Cell-Scanner) / LTE synchronization estimators | Uses known LTE synchronization structure and reports frequency offset; promising RF-based follow-up, but usable local downlink, tuner coverage, ARM64 build and estimator behavior remain unvalidated |
| Stable lab RF reference | Can separate receiver tuning error from an unknown broadcast transmitter; hardware/setup would be a separate task |

Do not introduce automatic correction chasing into the listening pipeline.
A future website diagnostic would need explicit interruption/ownership,
progress/cancel, timed cleanup, reference-health metadata and a reviewable
proposed result. It is not implemented by this research.
