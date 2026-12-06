import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Settings:
    data_dir: Path
    origin: str
    root: Path
    inventory: Path | None = None
    audio_file: Path | None = None
    radio_status: Path | None = None
    receiver_access: Path | None = None
    radio_socket: Path | None = None
    session_hours: int = 8

    def __post_init__(self):
        url = urlsplit(self.origin)
        if url.scheme != "https" and not (
            url.scheme == "http" and url.hostname in {"localhost", "127.0.0.1", "testserver"}
        ):
            raise ValueError("Use HTTPS, or an explicit loopback development origin")
        if url.path or url.query or url.fragment or url.username or not url.hostname:
            raise ValueError("SDR_PUBLIC_ORIGIN must be a bare origin")

    @property
    def secure(self):
        return self.origin.startswith("https://")

    @property
    def cookie(self):
        return "__Host-sdr_session" if self.secure else "sdr_session"

    @classmethod
    def from_env(cls):
        root = Path(__file__).resolve().parents[3]
        return cls(
            data_dir=Path(os.environ.get("SDR_DATA_DIR", str(root / "local/runtime"))),
            origin=os.environ.get("SDR_PUBLIC_ORIGIN", "http://127.0.0.1:9080"),
            root=root,
            inventory=Path(os.environ["SDR_INVENTORY_FILE"])
            if os.environ.get("SDR_INVENTORY_FILE")
            else None,
            audio_file=Path(os.environ["SDR_AUDIO_FILE"])
            if os.environ.get("SDR_AUDIO_FILE")
            else root / "local/test-tone.mp3",
            radio_status=Path(os.environ["SDR_RADIO_STATE_FILE"])
            if os.environ.get("SDR_RADIO_STATE_FILE")
            else None,
            radio_socket=Path(os.environ["SDR_RADIO_SOCKET"]) if os.environ.get("SDR_RADIO_SOCKET") else None,
            receiver_access=Path(os.environ["SDR_ACCESS_STATE_FILE"])
            if os.environ.get("SDR_ACCESS_STATE_FILE")
            else None,
        )
