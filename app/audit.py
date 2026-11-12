"""The audit log: a diary written in pen.

Each action becomes one line in a file: who, what, when.
There is a function to add a line and a function to read lines.
There is on purpose NO function to edit or delete a line.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG_FILE = ROOT / "data" / "audit_log.jsonl"   # one JSON record per line


def log_action(who, action, system_id, details=None, path=LOG_FILE):
    """Add one line to the end of the log and return it."""
    entry = {
        "when": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "who": who,
        "action": action,
        "system": system_id,
        "details": details or {},
    }
    # "a" means append: write at the end, never overwrite.
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def read_log(path=LOG_FILE):
    """Read every line of the log, oldest first."""
    path = Path(path)
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]
