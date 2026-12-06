"""Explicit ctypes bindings to our pinned, bias-tee-off librtlsdr build."""

import ctypes as c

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

    def close(self):
        if self.handle:
            self.lib.rtlsdr_close(self.handle)
            self.handle = c.c_void_p()
