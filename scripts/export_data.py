from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.core.database import export_json

if __name__ == "__main__":
    export_json("edupilot_export.json")
    print("Exported database to edupilot_export.json")
