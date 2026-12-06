# Linux drivers and receiver software

Research date: 2026-12-06. Candidates and technical constraints only; no host
inspection, driver change or runtime selection. Exact upstream revisions and
release assets are in [upstream-snapshot.json](upstream-snapshot.json).

## The Linux path and the Airspy clarification

The owner confirmed “Airspy / SDR# guidance.” SDR# is an application distributed
through Airspy; that does not make our RTL2832U-based V3 an Airspy receiver.
SDR++ lists `rtl_sdr_source` with `librtlsdr`, `airspy_source` with `libairspy`,
and `sdrplay_source` with the SDRplay API separately. The Windows Zadig/WinUSB
instructions do not describe Ubuntu USB access.
[SDR++ source-module table](https://github.com/AlexandreRouma/SDRPlusPlus/blob/bad387c032d7299b6927a0c462cf98eaedaba835/readme.md),
[RTL-SDR quick start](https://www.rtl-sdr.com/rtl-sdr-quick-start-guide/).

The conceptual receive path is:

```text
antenna → V3 USB receiver → Linux USB access / libusb → librtlsdr
        → IQ samples → demodulator or protocol decoder
        → client audio / spectrum / decoded data / saved artifacts
```

These are distinct layers. A successful USB open cannot demonstrate correct
demodulation, and Pi-local audio cannot demonstrate playback on a phone. Container
packaging does not remove the host's USB binding and permissions requirements.

| Layer | What matters for this project; not yet verified |
| --- | --- |
| Identity | USB vendor/product, serial, actual V3/tuner, stable selection after unplug/reboot |
| Kernel ownership | The DVB TV driver may claim the interface before an SDR application; inspect binding before proposing detach/blacklist |
| Permissions | A udev rule and suitable process identity may be needed; host device visibility and container access are separate |
| User-space library | Identify actual `librtlsdr` path/version used by each process; avoid accidental `/usr` versus `/usr/local` mixtures |
| USB/IQ transport | Confirm requested/actual sample rate and lost-sample behavior under existing boat workloads |
| RF settings | Gain/AGC, frequency correction, sample mode and bias-tee state must be explicit and observable |
| Receiver ownership | Only the designated acquisition owner may open/retune the device; process exit and hotplug require recovery semantics |

The quick-start Linux section recommends SDR++ or GQRX and discusses libusb,
udev and the conflicting DVB module. It also includes broad library-removal
commands. At review, it clones `rtl-sdr-blog` but then changes to `rtl-sdr`, a
directory-name mismatch. It describes “official Osmocom” drivers while linking
the Blog fork. Treat it as an introduction, not a host-safe installation script.
No removal, blacklist, kernel detach or reboot was performed.
[Quick-start Linux section](https://www.rtl-sdr.com/rtl-sdr-quick-start-guide/).

## V3-specific driver findings

The manufacturer's V3 guide recommends its Blog driver fork and describes HF
direct sampling on the **Q branch**, approximately 500 kHz–28.8 MHz. It warns
about mirrored signals around 14.4 MHz, reduced medium-wave sensitivity in newer
V3 batches, and the need for an appropriate HF antenna. Its bias tee is a DC
power output, not transmission; keep it off with the unknown antenna arrangement.
[V3 user guide](https://www.rtl-sdr.com/rtl-sdr-blog-v-3-dongles-user-guide/).

There is a significant version-sensitive discrepancy: that guide describes
automatic switching below 28.8 MHz, whereas the reviewed Blog source switches
eligible R820T devices below **24 MHz** when automatic mode is selected. The
code uses Q direct sampling in that case. Therefore 24–28.8 MHz behavior must
not be inferred from the guide alone; the eventual application needs the loaded
driver's actual mode and appropriate explicit selection. This is a source finding,
not a measurement of this dongle.
[Pinned tuning implementation](https://github.com/rtlsdrblog/rtl-sdr-blog/blob/67d4a4ed54e964be128a69c05bf95625a16c52d2/src/librtlsdr.c#L908).

The fork also documents legacy offset-tuning/bias-tee behavior and EEPROM
forced-bias settings. Do not carry a generic “offset tuning” control across
drivers without checking its meaning; do not write EEPROM or enable bias power
as routine setup. Ordinary tuner-gain controls may not have the same effect
when the tuner is bypassed by direct sampling.
[Blog driver notes](https://github.com/rtlsdrblog/rtl-sdr-blog/blob/67d4a4ed54e964be128a69c05bf95625a16c52d2/README).

Both the [Blog fork](https://github.com/rtlsdrblog/rtl-sdr-blog) and
[Osmocom rtl-sdr](https://github.com/osmocom/rtl-sdr) are research candidates.
The Blog snapshot has release V1.4.1; the recorded Osmocom commit is an alternative
source baseline. Their GPL-2.0 repository license metadata does not settle every
linked dependency. Choosing one requires consistent linkage across SDR++, command
line tools and decoders; installing several driver variants is not itself a fix.

## What SDR++ provides, and what the website still needs

SDR++ offers a native receiver GUI, spectrum/waterfall, multiple VFOs within the
available input bandwidth, and modular sources/sinks. Its current module table
marks RTL-SDR, RTL-TCP, network sink and rig-control support working; scanner is
beta, scheduler unfinished, and the Soapy source deprecated. Those statuses
should not be converted into promises for our scan/schedule pages.
[Pinned README](https://github.com/AlexandreRouma/SDRPlusPlus/blob/bad387c032d7299b6927a0c462cf98eaedaba835/readme.md).

The rolling nightly release currently lists
`sdrpp_ubuntu_resolute_aarch64.deb`, alongside other ARM64 distributions. This
is useful Ubuntu 26.04/ARM64 packaging evidence, not a passed Pi 5 install. The
nightly release's original publication date is old because assets are replaced;
asset update time and digest are more informative. The dated stable 1.0.4 release
is not interchangeable with today's nightly. Neither was installed.
[Official release assets](https://github.com/AlexandreRouma/SDRPlusPlus/releases/tag/nightly).

The inspected `--server` mode defaults to address `0.0.0.0`, TCP port 5259. It
sends IQ/control packets in its own protocol, including frequency and sample
type commands; it is not an HTTP page or browser audio endpoint. The handler
rejects a second simultaneously connected client. We cannot assume this is the
multi-user receiver controller required by the website, or expose it as HTTPS
9443 merely by renaming a port.
[Arguments](https://github.com/AlexandreRouma/SDRPlusPlus/blob/bad387c032d7299b6927a0c462cf98eaedaba835/core/src/command_args.cpp),
[Server](https://github.com/AlexandreRouma/SDRPlusPlus/blob/bad387c032d7299b6927a0c462cf98eaedaba835/core/src/server.cpp),
[Protocol](https://github.com/AlexandreRouma/SDRPlusPlus/blob/bad387c032d7299b6927a0c462cf98eaedaba835/core/src/server_protocol.h).

This leaves several possible roles open: a reference receiver for diagnosis,
a native remote-IQ client, or components behind a custom adapter. A remotely
displayed desktop would still need a deliberate browser-audio solution and would
not inherently implement the supplied eleven-page design. No role is selected.

| Candidate approach | Useful evidence | Unresolved fit |
| --- | --- | --- |
| SDR++ | Native DSP/GUI, ARM64 release asset, separate server/source modules; GPL-3.0 metadata | Headless audio/control adapter, browser controls, concurrency, lifecycle, image compatibility |
| Direct librtlsdr plus demodulators/decoders | IQ ownership and per-task tools can be independent of UI; rtl-sdr tree includes diagnostic/audio tools | DSP quality, common control API, process supervision, audio transport and shared sample handling |
| OpenWebRX | Already a multi-user browser receiver with WebSocket/Web Audio/Canvas; AM/FM/SSB/CW; Pi/Docker setup documented | Custom eleven-page workflow, sensor investigations, all decoder integrations, current ARM64 image/dependencies; AGPL-3.0 |

[rtl-sdr source](https://github.com/rtlsdrblog/rtl-sdr-blog/tree/67d4a4ed54e964be128a69c05bf95625a16c52d2/src),
[OpenWebRX README](https://github.com/jketterl/openwebrx/blob/640c5b0b3e19b10d823a7ee703f2a683ec848eac/README.md).
The comparison identifies options; it does not adopt a framework or backend.

## Implications common to audio and decoding

One dongle has one instantaneous capture window. Nearby channels may be
channelized from it, but more VFOs do not create separate tuners. Marine voice,
1090 MHz ADS-B and medium-wave AM cannot run continuously together on this V3.
Scans, satellite captures and decoder switches must share the same ownership
model. Opening another page must not silently interrupt the current task.

IQ transfer and listening audio have very different costs. For an illustrative
2.4 million complex samples/second stored as unsigned 8-bit I plus 8-bit Q,
the arithmetic is 4.8 MB/s, 38.4 Mbit/s before overhead, or 2.88 GB in ten minutes.
That is a capacity example, not a verified loss-free device rate. Sixteen GB of
RAM does not eliminate USB, CPU, storage or network limits. Narrowband decoded
audio can be much smaller; the browser should not need raw IQ just to listen.

Future audio choices must account for explicit user Play, browser buffering,
local mute/volume, reconnect and multi-listener behavior. Decoder input must
remain appropriate IQ/discriminator data: squelch, lossy audio compression and
speech filters can destroy digital signals. Browser playback and decoder input
therefore need distinct handling even if sourced from the same reception.

Still unmeasured: dongle identity, loaded libraries, antenna, signal quality,
frequency error, dropouts, CPU/thermal load, browser latency and existing-service
coexistence. Research is complete enough to inform a later planning discussion;
it is not authorization to perform that work now.
