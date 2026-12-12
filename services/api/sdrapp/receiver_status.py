"""Read cached receiver observations; HTTP requests never access USB."""

import json
from pathlib import Path
import time
from typing import Literal

from pydantic import BaseModel, Field, ValidationError


class Identity(BaseModel):
    manufacturer: str
    product: str
    serial: str
    tuner: str
    gain_steps_db: list[float] = Field(max_length=128)
    rtl_clock_hz: int
    tuner_clock_hz: int
    sampling_mode: str
    frequency_correction_ppm: int
    configured_sample_rate_hz: int | None
    bias_tee: str
    bias_voltage_verified: bool


class Observation(BaseModel):
    state: Literal[
        "starting",
        "idle",
        "absent",
        "busy",
        "permission_denied",
        "error",
        "stopped",
        "receiving",
        "scanning",
        "holding",
    ]
    reason: str
    observed_at: float
    identity: Identity | None
    opened_at: float | None
    open_attempts: int
    uptime_seconds: int = 0
    backend_version: str
    driver_revision: str
    bias_policy: str
    acquisition_enabled: bool
    task: str | None = None
    frequency_hz: int | None = None
    mode: Literal["NFM", "AM"] | None = None
    rf_bandwidth_hz: int | None = None
    rtl_agc: bool | None = None
    tuner_agc: bool | None = None
    calibration_ppm: int = 0
    calibration_error: str | None = None
    boot_id: str | None = None
    revision: int = 0
    epoch: int = 0
    owner: str | None = None
    owner_client_id: str | None = None
    metrics: dict | None = None
    scan: dict | None = None
    weather_comparison: dict | None = None
    gain_sweep: dict | None = None
    recording: dict | None = None
    recordings: dict | None = None
    history: list[dict] = Field(default_factory=list, max_length=40)
    queue_dropped_samples: int = 0
    configured_gain_db: float | None = None
    squelch_db: float = 6
    deemphasis: bool = False
    duration_seconds: int = 1800
    remaining_seconds: int | None = None
    samples_acquired: int = 0
    sample_loss: None = None


def read_json(path: Path | None):
    try:
        if path is None or path.stat().st_size > 65536:
            return None
        result = json.loads(path.read_text())
        return result if isinstance(result, dict) else None
    except OSError, ValueError:
        return None


def fresh(data, now, limit):
    timestamp = data.get("observed_at") if data else None
    return (
        isinstance(timestamp, (int, float))
        and not isinstance(timestamp, bool)
        and -5 <= now - timestamp <= limit
    )


def receiver_status(path, access_path, now=None):
    now = time.time() if now is None else now
    base = {
        "state": "not_configured",
        "reason": "Live receiver integration is not enabled.",
        "task": None,
        "frequency_hz": None,
        "mode": None,
        "revision": 0,
        "identity": None,
        "backend_status": "not_configured",
        "observation_age_seconds": None,
        "samples_acquired": 0,
        "sample_loss": None,
        "acquisition_enabled": False,
    }
    if path is None:
        return base
    access = read_json(access_path)
    candidate = read_json(path)
    if access and fresh(access, now, 20) and access.get("state") != "ready":
        base.update(
            state=access.get("state", "error"),
            reason=access.get("reason", "USB access unavailable."),
            backend_status="waiting_for_device",
            access=access,
        )
        return base
    try:
        observed = Observation.model_validate(candidate).model_dump()
    except ValidationError, TypeError:
        base.update(
            state="backend_unavailable",
            reason="Receiver service has not published a valid observation.",
            backend_status="unavailable",
        )
        return base
    age = max(0, now - observed["observed_at"])
    if not fresh(observed, now, 12):
        base.update(
            state="backend_stale",
            reason="Receiver heartbeat is stale; current USB readiness is unknown.",
            backend_status="stale",
            observation_age_seconds=round(age, 1),
        )
        return base
    result = {
        **base,
        **observed,
        "backend_status": "running",
        "observation_age_seconds": round(age, 1),
        "access": access if fresh(access, now, 20) else None,
        "access_stale": not fresh(access, now, 20),
    }
    return result
