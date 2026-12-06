"""Keep bias-tee GPIO off even when EEPROM requests forced power; never write EEPROM.

Apply only to the checksum-pinned Blog source. Preserve the original source and
this patch in the image. The receiver service does not expose raw GPIO controls.
"""
from pathlib import Path
import sys

path = Path(sys.argv[1])
source = path.read_text()
changes = {
    "dev->force_bt = (buf[7] & 0x02) ? 0 : 1;":
        "dev->force_bt = 0; /* TRAVBOAT: no automatic antenna DC power. */",
    "if(gpio == 0 && dev->force_bt)\n\t\ton = 1;":
        "if(gpio == 0)\n\t\ton = 0; /* TRAVBOAT: bias tee locked off. */",
}
for old, new in changes.items():
    if source.count(old) != 1:
        raise SystemExit("Unexpected driver source; bias-tee patch not applied")
    source = source.replace(old, new)
path.write_text(source)
