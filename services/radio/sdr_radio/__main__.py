import json
import os
from pathlib import Path
import signal
import tempfile
import time

from . import __version__, DRIVER_REVISION
from .device import Device, DeviceError


def atomic_write(target, data):
    with tempfile.NamedTemporaryFile(mode="w", dir=target.parent, delete=False) as f:
        json.dump(data, f)
        f.flush()
        temporary = Path(f.name)
    temporary.chmod(0o644)
    temporary.replace(target)


class Receiver:
    def __init__(self, factory, clock=time.monotonic):
        self.factory, self.clock = factory, clock
        self.started = clock()
        self.device = None
        self.retry_at = 0
        self.data = {
            "state": "starting",
            "reason": "Opening the selected receiver.",
            "identity": None,
            "opened_at": None,
            "open_attempts": 0,
            "task": None,
            "frequency_hz": None,
            "mode": None,
            "sample_loss": None,
            "samples_acquired": 0,
            "backend_version": __version__,
            "driver_revision": DRIVER_REVISION,
            "bias_policy": "locked_off",
            "acquisition_enabled": False,
        }

    def tick(self):
        now = self.clock()
        try:
            if self.device is not None:
                self.device.heartbeat()
            elif now >= self.retry_at:
                self.data["open_attempts"] += 1
                self.device = self.factory()
                self.data["identity"] = self.device.open()
                self.data.update(
                    state="idle",
                    reason="Receiver open and ready; no samples are being acquired.",
                    opened_at=time.time(),
                )
        except (DeviceError, OSError) as error:
            if self.device is not None:
                self.device.close()
            self.device = None
            self.data.update(
                state=getattr(error, "state", "error"),
                reason=getattr(error, "reason", "Receiver library unavailable."),
                identity=None,
                opened_at=None,
            )
            self.retry_at = now + 10
        return {
            **self.data,
            "observed_at": time.time(),
            "uptime_seconds": round(now - self.started),
        }

    def close(self):
        if self.device is not None:
            self.device.close()
            self.device = None


def main():
    target = Path(os.environ["SDR_RADIO_STATE"])
    serial = os.environ["SDR_DEVICE_SERIAL"]
    stopping = False

    def stop(*_):
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    receiver = Receiver(lambda: Device(serial))
    try:
        while not stopping:
            atomic_write(target, receiver.tick())
            time.sleep(2)
    finally:
        receiver.close()
        atomic_write(
            target,
            {
                **receiver.data,
                "state": "stopped",
                "identity": None,
                "reason": "Receiver service stopped.",
                "observed_at": time.time(),
            },
        )


if __name__ == "__main__":
    main()
