"""Receiver-specific software PPM preference; never writes device EEPROM."""

import json
import os
from pathlib import Path
import tempfile


def load_calibration(path, serial):
    if path is None:
        return 0, None
    try:
        if not path.exists():
            return 0, None
        if path.stat().st_size > 1024:
            raise ValueError("Oversized calibration")
        data = json.loads(path.read_text())
        if data.get("version") != 1 or type(data.get("ppm")) is not int or not -100 <= data["ppm"] <= 100:
            raise ValueError("Invalid calibration")
        if data.get("serial") != serial:
            return 0, "Saved correction belongs to another receiver; using 0 ppm."
        return data["ppm"], None
    except (OSError, ValueError, AttributeError):
        return 0, "Saved calibration could not be read; using 0 ppm."


def save_calibration(path, serial, ppm):
    if path is None:
        return
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
            temporary = Path(f.name)
            json.dump({"version": 1, "serial": serial, "ppm": ppm}, f)
            f.flush()
            os.fsync(f.fileno())
        temporary.chmod(0o600)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
