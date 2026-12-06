import json
import os
from pathlib import Path
import sys
import time

try:
    data = json.loads(Path(os.environ["SDR_RADIO_STATE"]).read_text())
    # A healthy supervisor may truthfully report absent/busy/permission denied.
    healthy = 0 <= time.time() - data["observed_at"] < 12
except OSError, ValueError, KeyError, TypeError:
    healthy = False
sys.exit(0 if healthy else 1)
