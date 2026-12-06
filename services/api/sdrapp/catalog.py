"""Page registry and reference selections; these are never live radio readings."""

from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


class Channel(BaseModel):
    label: str
    hz: int
    purpose: str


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
        description="Your boat’s listening station. One receiver, eleven ways to explore.",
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
                (f"{hz / 1e6:.3f}", hz, "NOAA weather carrier")
                for hz in range(162400000, 162550001, 25000)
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
        initial=121500000,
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
]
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
    action: Literal["tune", "scan", "seek", "stop", "capture", "decode"]
    expected_revision: int = Field(ge=0)
    frequency_hz: int | None = Field(default=None, ge=100000, le=2000000000)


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
