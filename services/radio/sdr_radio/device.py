"""Explicit ctypes bindings to our pinned, bias-tee-off librtlsdr build."""

import ctypes as c
import queue
import threading

TUNERS = {
    0: "Unknown",
    1: "E4000",
    2: "FC0012",
    3: "FC0013",
    4: "FC2580",
    5: "R820T / R820T2 family",
    6: "R828D",
}


class DeviceError(Exception):
    def __init__(self, code, operation):
        self.code = code
        self.state = {-3: "permission_denied", -4: "absent", -6: "busy"}.get(code, "error")
        self.reason = f"{operation} failed (USB/library result {code})."
        super().__init__(self.reason)


class Device:
    def __init__(self, serial, library="/opt/rtlsdr/lib/librtlsdr.so.0"):
        self.serial = serial
        self.samples = queue.Queue(maxsize=8)
        self.thread = None
        self.dropped_samples = 0
        self.sample_count = 0
        self.read_result = None
        self.callback_type = c.CFUNCTYPE(None, c.POINTER(c.c_ubyte), c.c_uint32, c.c_void_p)
        self.lib = c.CDLL(library)
        self.handle = c.c_void_p()
        self._bind("rtlsdr_get_device_count", [], c.c_uint32)
        self._bind(
            "rtlsdr_get_device_usb_strings", [c.c_uint32, c.c_void_p, c.c_void_p, c.c_void_p]
        )
        self._bind("rtlsdr_open", [c.POINTER(c.c_void_p), c.c_uint32])
        self._bind("rtlsdr_close", [c.c_void_p])
        self._bind("rtlsdr_get_usb_strings", [c.c_void_p, c.c_void_p, c.c_void_p, c.c_void_p])
        self._bind("rtlsdr_get_tuner_type", [c.c_void_p])
        self._bind("rtlsdr_get_tuner_gains", [c.c_void_p, c.c_void_p])
        self._bind(
            "rtlsdr_get_xtal_freq", [c.c_void_p, c.POINTER(c.c_uint32), c.POINTER(c.c_uint32)]
        )
        self._bind("rtlsdr_set_bias_tee", [c.c_void_p, c.c_int])
        self._bind("rtlsdr_get_direct_sampling", [c.c_void_p])
        self._bind("rtlsdr_get_freq_correction", [c.c_void_p])
        self._bind("rtlsdr_get_sample_rate", [c.c_void_p], c.c_uint32)

        self._bind("rtlsdr_set_center_freq", [c.c_void_p, c.c_uint32])
        self._bind("rtlsdr_get_center_freq", [c.c_void_p], c.c_uint32)
        self._bind("rtlsdr_set_sample_rate", [c.c_void_p, c.c_uint32])
        self._bind("rtlsdr_set_tuner_gain_mode", [c.c_void_p, c.c_int])
        self._bind("rtlsdr_set_tuner_gain", [c.c_void_p, c.c_int])
        self._bind("rtlsdr_set_agc_mode", [c.c_void_p, c.c_int])
        self._bind("rtlsdr_set_freq_correction", [c.c_void_p, c.c_int])
        self._bind("rtlsdr_reset_buffer", [c.c_void_p])
        self._bind(
            "rtlsdr_read_async",
            [c.c_void_p, self.callback_type, c.c_void_p, c.c_uint32, c.c_uint32],
        )
        self._bind("rtlsdr_cancel_async", [c.c_void_p])

    def _bind(self, name, args, result=c.c_int):
        f = getattr(self.lib, name)
        f.argtypes, f.restype = args, result

    @staticmethod
    def _check(code, operation):
        if code < 0:
            raise DeviceError(code, operation)
        return code

    @staticmethod
    def _strings():
        return [c.create_string_buffer(256) for _ in range(3)]

    def open(self):
        count = self.lib.rtlsdr_get_device_count()
        candidates = []
        access_error = None
        for index in range(count):
            strings = self._strings()
            result = self.lib.rtlsdr_get_device_usb_strings(index, *strings)
            if result < 0:
                access_error = result
                continue
            if strings[2].value.decode("utf-8", "replace") == self.serial:
                candidates.append(index)
        if not candidates:
            raise DeviceError(access_error or -4, "Selected receiver lookup")
        if len(candidates) != 1:
            raise DeviceError(-99, "Ambiguous receiver identity")
        self._check(self.lib.rtlsdr_open(c.byref(self.handle), candidates[0]), "Receiver open")
        self._check(self.lib.rtlsdr_set_bias_tee(self.handle, 0), "Bias tee off")
        return self.describe()

    def describe(self):
        strings = self._strings()
        self._check(self.lib.rtlsdr_get_usb_strings(self.handle, *strings), "Device identity read")
        manufacturer, product, serial = [x.value.decode("utf-8", "replace") for x in strings]
        if serial != self.serial:
            raise DeviceError(-99, "Receiver identity changed")
        count = self._check(
            self.lib.rtlsdr_get_tuner_gains(self.handle, None), "Gain capability read"
        )
        if count > 128:
            raise DeviceError(-99, "Unexpected gain capability count")
        gains = (c.c_int * max(1, count))()
        if count:
            self._check(self.lib.rtlsdr_get_tuner_gains(self.handle, gains), "Gain capability read")
        rtl_clock, tuner_clock = c.c_uint32(), c.c_uint32()
        self._check(
            self.lib.rtlsdr_get_xtal_freq(self.handle, c.byref(rtl_clock), c.byref(tuner_clock)),
            "Clock read",
        )
        mode = self._check(self.lib.rtlsdr_get_direct_sampling(self.handle), "Sampling mode read")
        return {
            "manufacturer": manufacturer,
            "product": product,
            "serial": serial,
            "tuner": TUNERS.get(self.lib.rtlsdr_get_tuner_type(self.handle), "Unknown"),
            "gain_steps_db": [gains[i] / 10 for i in range(count)],
            "rtl_clock_hz": rtl_clock.value,
            "tuner_clock_hz": tuner_clock.value,
            "sampling_mode": {0: "Quadrature", 1: "Direct I", 2: "Direct Q"}.get(mode, "Unknown"),
            "frequency_correction_ppm": self.lib.rtlsdr_get_freq_correction(self.handle),
            "configured_sample_rate_hz": self.lib.rtlsdr_get_sample_rate(self.handle) or None,
            "bias_tee": "off_requested_locked",
            "bias_voltage_verified": False,
        }

    def heartbeat(self):
        strings = self._strings()
        self._check(self.lib.rtlsdr_get_usb_strings(self.handle, *strings), "USB heartbeat")
        if strings[2].value.decode("utf-8", "replace") != self.serial:
            raise DeviceError(-99, "Receiver identity changed")

    def start(self, frequency_hz, gain_db, ppm):
        from .dsp import IQ_RATE, BLOCK_BYTES

        self.stop()
        if self.lib.rtlsdr_get_freq_correction(self.handle) != ppm:
            self._check(
                self.lib.rtlsdr_set_freq_correction(self.handle, ppm), "Frequency correction"
            )
        if self.lib.rtlsdr_get_freq_correction(self.handle) != ppm:
            raise DeviceError(-99, "Frequency correction readback")
        self._check(self.lib.rtlsdr_set_sample_rate(self.handle, IQ_RATE), "Sample rate")
        self._check(self.lib.rtlsdr_set_agc_mode(self.handle, 0), "RTL digital AGC off")
        self._check(
            self.lib.rtlsdr_set_tuner_gain_mode(self.handle, int(gain_db is not None)), "Gain mode"
        )
        if gain_db is not None:
            self._check(
                self.lib.rtlsdr_set_tuner_gain(self.handle, round(gain_db * 10)), "Gain setting"
            )
        self._check(
            self.lib.rtlsdr_set_center_freq(self.handle, frequency_hz + IQ_RATE // 4), "Tuning"
        )
        actual = self.lib.rtlsdr_get_center_freq(self.handle)
        if actual != frequency_hz + IQ_RATE // 4:
            raise DeviceError(-99, "Tuning readback")
        self._check(self.lib.rtlsdr_reset_buffer(self.handle), "Sample buffer reset")
        while not self.samples.empty():
            self.samples.get_nowait()
        self.read_result = None

        def callback(buffer, length, _):
            self.sample_count += length // 2
            try:
                self.samples.put_nowait(c.string_at(buffer, length))
            except queue.Full:
                self.dropped_samples += length // 2

        self.callback = self.callback_type(callback)

        def acquire():
            self.read_result = self.lib.rtlsdr_read_async(
                self.handle, self.callback, None, 8, BLOCK_BYTES
            )

        self.thread = threading.Thread(target=acquire, name="rtl-usb", daemon=True)
        self.thread.start()

    def stop(self):
        if self.thread:
            # cancel can race the native async initialization; retry until joined.
            for _ in range(30):
                self.lib.rtlsdr_cancel_async(self.handle)
                self.thread.join(0.1)
                if not self.thread.is_alive():
                    break
            if self.thread.is_alive():
                raise RuntimeError("USB reader failed to stop; supervisor must restart")
            self.thread = None

    def close(self):
        self.stop()
        if self.handle:
            self.lib.rtlsdr_close(self.handle)
            self.handle = c.c_void_p()
