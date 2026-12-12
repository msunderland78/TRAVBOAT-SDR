"""Page registry and reference selections; these are never live radio readings."""

import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


class Channel(BaseModel):
    label: str
    hz: int
    purpose: str
    scan_eligible: bool = True
    channel_id: str = ""
    note: str = ""


class Module(BaseModel):
    id: str
    title: str
    short: str
    kind: str
    icon: str
    description: str
    mode: str = ""
    low: int = 0
    high: int = 0
    step: int = 1
    initial: int = 0
    channels: list[Channel] = Field(default_factory=list)
    implementation: str = "planned"


def channels(rows):
    return [Channel(label=a, hz=b, purpose=c) for a, b, c in rows]


MODULES = [
    Module(
        id="home",
        title="Receiver overview",
        short="RTL-SDR",
        kind="Status",
        icon="receiver",
        description="Your boat’s listening station. One receiver, thirteen ways to explore.",
        implementation="ready",
    ),
    Module(
        id="marine-vhf",
        title="Marine VHF",
        short="Marine VHF",
        kind="NFM audio",
        icon="radio",
        description="Marine voice, calling channels and local traffic.",
        mode="NFM",
        low=156000000,
        high=162025000,
        step=25000,
        initial=156800000,
        channels=channels(
            [
                ("16", 156800000, "Distress, safety & calling"),
                ("9", 156450000, "Boater calling"),
                ("13", 156650000, "Bridge-to-bridge"),
                ("6", 156300000, "Intership safety"),
                ("68", 156425000, "Non-commercial"),
                ("72", 156625000, "Non-commercial intership"),
            ]
        ),
    ),
    Module(
        id="marine-weather",
        title="Marine weather",
        short="Weather",
        kind="NFM audio",
        icon="weather",
        description="Find a weather broadcast and keep conditions within earshot.",
        mode="NFM",
        low=162400000,
        high=162550000,
        step=25000,
        initial=162550000,
        channels=channels(
            [
                (f"WX{number}", hz, "Continuous NOAA weather broadcast")
                for number, hz in [(2,162400000),(4,162425000),(5,162450000),(3,162475000),(6,162500000),(7,162525000),(1,162550000)]
            ]
        ),
    ),
    Module(
        id="aircraft-voice",
        title="Aircraft voice",
        short="Aircraft Voice",
        kind="AM audio",
        icon="aircraft",
        description="Listen to civil airband voice. Aircraft positions have their own page.",
        mode="AM",
        low=118000000,
        high=136975000,
        step=25000,
        initial=119100000,
        channels=channels([("Guard", 121500000, "Civil emergency reference")]),
    ),
    Module(
        id="fm-radio",
        title="FM radio",
        short="FM Radio",
        kind="WFM audio",
        icon="broadcast",
        description="Broadcast radio, saved stations and a place for the next discovery.",
        mode="WFM",
        low=87500000,
        high=108000000,
        step=100000,
        initial=101100000,
    ),
    Module(
        id="am-radio",
        title="AM radio",
        short="AM Radio",
        kind="AM audio",
        icon="antenna",
        description="News and entertainment on medium wave. V3 sampling validation comes next.",
        mode="AM",
        low=520000,
        high=1710000,
        step=10000,
        initial=1000000,
    ),
    Module(
        id="ham-hf",
        title="HAM HF",
        short="HAM HF",
        kind="SSB audio",
        icon="radio",
        description="Explore HF with fine tuning, sideband selection and dedicated filters.",
        mode="USB",
        low=500000,
        high=30000000,
        step=100,
        initial=14200000,
    ),
    Module(
        id="sensor-sniffer",
        title="Sensor sniffer",
        short="Sensors",
        kind="Investigate",
        icon="sensor",
        description="Find a signal. Capture the evidence. Work toward understanding it.",
    ),
    Module(
        id="aircraft-map",
        title="Aircraft map",
        short="Aircraft Map",
        kind="ADS-B data",
        icon="radar",
        description="Aircraft overhead, with a map and range relative to a fresh boat position.",
    ),
    Module(
        id="marine-ais",
        title="Marine AIS",
        short="Marine AIS",
        kind="Backup receive",
        icon="ship",
        description="A receive-only backup to your dedicated AIS transceiver.",
    ),
    Module(
        id="weather-satellites",
        title="Weather satellites",
        short="Satellites",
        kind="Images",
        icon="satellite",
        description="Receive a pass, decode the recording and explore the weather image.",
    ),
    Module(
        id="navtex",
        title="NAVTEX",
        short="NAVTEX",
        kind="Marine text",
        icon="bulletin",
        description="Maritime safety messages, forecasts and navigational warnings by radio.",
    ),
    Module(
        id="weather-fax",
        title="Weather Fax (HF)",
        short="Weather Fax",
        kind="HF charts",
        icon="chart",
        description="Weather charts received over HF radio, saved for viewing onboard.",
    ),
]
MARINE_PACK = json.loads((Path(__file__).resolve().parents[3]/"config/bands/us-marine-vhf-2026-12.json").read_text())
marine_channels = []
for record in MARINE_PACK["channels"]:
    if not record["voice"]:
        continue
    alias = " / ".join(dict.fromkeys([record["channel"], *record["aliases"]]))
    choices = [("ships", record["ships_hz"]), ("shore", record["shore_hz"])] if record["ships_hz"] != record["shore_hz"] else [("simplex", record["ships_hz"])]
    for side, hz in choices:
        if hz is None:
            continue
        label = alias + (" · hear " + side if len(choices) > 1 else "")
        marine_channels.append(Channel(label=label, hz=hz, purpose=record["purpose"],
                                       scan_eligible=record["scan_eligible"], channel_id=record["channel"]+"-"+side, note=record["note"]))
marine = next(m for m in MODULES if m.id == "marine-vhf")
marine.channels = sorted(marine_channels, key=lambda c:(0 if c.hz==156800000 else 1 if c.hz==156450000 else 2, c.hz, c.label))
marine.implementation = "in_progress"
next(m for m in MODULES if m.id == "marine-weather").implementation = "in_progress"
AIRCRAFT_PACK = json.loads((Path(__file__).resolve().parents[3]/"config/bands/us-dca-aircraft-2026-12.json").read_text())
aircraft = next(m for m in MODULES if m.id == "aircraft-voice")
aircraft.channels = [Channel(**record) for record in AIRCRAFT_PACK["channels"]]
aircraft.implementation = "in_progress"
LIVE_VOICE_MODULES = {"marine-vhf", "marine-weather", "aircraft-voice"}
BY_ID = {m.id: m for m in MODULES}


class PresetInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    module: str
    name: str = Field(min_length=1, max_length=60)
    frequency_hz: int
    mode: Literal["NFM", "AM", "WFM", "USB", "LSB", "CW"]


class PreferencesInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    units: Literal["nautical", "metric"] = "nautical"
    preferred_module: str = "home"


class ReceiverCommand(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    request_id: str = Field(min_length=8, max_length=80)
    module: str
    action: Literal[
        "tune", "scan", "seek", "compare", "stop", "capture", "decode", "settings", "resume",
        "gain_sweep", "record", "record_stop",
    ]
    expected_revision: int = Field(ge=0)
    frequency_hz: int | None = Field(default=None, ge=100000, le=2000000000)
    boot_id: str = Field(default="", max_length=80)
    client_id: str = Field(default="", max_length=80)
    gain_db: float | None = None
    ppm: int | None = Field(default=None, ge=-100, le=100)
    squelch_db: float = Field(default=6, ge=0, le=30)
    deemphasis: bool | None = None
    duration_seconds: int = Field(default=1800, ge=10, le=3600)
    frequencies: list[int] = Field(default_factory=list, max_length=32)
    dwell_seconds: float = Field(default=0.8, ge=0.4, le=3)
    hang_seconds: float = Field(default=2, ge=0.5, le=5)
    takeover: bool = False
    record_seconds: int = Field(default=30, ge=5, le=60)
    note: str = Field(default="", max_length=120)


class BoatPosition(BaseModel):
    source: str
    observed_at: str
    received_at: str
    valid: bool
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class AudioDescriptor(BaseModel):
    origin: Literal["live", "replay", "demo"]
    epoch: int = Field(ge=0)
    sample_rate: int = Field(ge=8000, le=192000)
    channels: Literal[1, 2]


class Artifact(BaseModel):
    id: str
    origin: Literal["live", "replay", "demo"]
    media_type: str
    size_bytes: int = Field(ge=0)
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")


class Job(BaseModel):
    id: str
    module: str
    state: Literal["queued", "running", "complete", "failed", "interrupted", "cancelled"]
    progress: float = Field(ge=0, le=1)
