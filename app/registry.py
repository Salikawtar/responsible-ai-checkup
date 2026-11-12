"""The registry: the list of AI systems we check, and their facts.

Think of it as a box of file cards, one card per AI system.
A fact set to None means "we don't know yet". That is different from False.
Unknown facts are what will trigger follow-up questions in step 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMO_FILE = ROOT / "data" / "demo_systems.json"
REGISTRY_FILE = ROOT / "data" / "registry.json"

# Every fact a system card can hold, and what kind of value it takes.
# The rules in step 2 will only use facts listed here.
FIELDS = {
    "sector": str,                  # employment, retail, public_services...
    "org_type": str,                # private_business, federal_government, provincial_public
    "province": str,                # ON, QC... (None for federal)
    "employee_count": int,
    "decides_about_people": bool,   # does it rank, approve or reject people?
    "uses_personal_info": bool,
    "is_generative": bool,          # does it write text or images?
    "talks_to_public": bool,        # do members of the public chat with it?
    "posting_discloses_ai": bool,   # do job postings say AI is used?
    "human_review_available": bool, # can a person review the AI's result?
}


def load_demo_systems():
    """Read the three made-up demo systems."""
    return json.loads(DEMO_FILE.read_text(encoding="utf-8"))


def load_registry(path=REGISTRY_FILE):
    """Read the registry. On first run, start from the demo systems."""
    path = Path(path)
    if not path.exists():
        save_registry(load_demo_systems(), path)
    return json.loads(path.read_text(encoding="utf-8"))


def save_registry(systems, path=REGISTRY_FILE):
    Path(path).write_text(json.dumps(systems, indent=2, ensure_ascii=False), encoding="utf-8")


def get_system(systems, system_id):
    for s in systems:
        if s["id"] == system_id:
            return s
    return None


def check_value(field, value):
    """Make sure a fact has the right kind of value. None (unknown) is always allowed."""
    if field not in FIELDS:
        raise ValueError(f"Unknown field: {field}")
    expected = FIELDS[field]
    if value is None:
        return
    # In Python, True counts as a number, so we block that case on purpose.
    if expected is int and isinstance(value, bool):
        raise ValueError(f"{field} must be a number")
    if not isinstance(value, expected):
        raise ValueError(f"{field} must be {expected.__name__}")


def update_fact(systems, system_id, field, value):
    """Change one fact on one system. Returns the old value (for the audit log)."""
    system = get_system(systems, system_id)
    if system is None:
        raise KeyError(f"No system with id {system_id}")
    check_value(field, value)
    old = system.get(field)
    system[field] = value
    return old


def unknown_facts(system):
    """List the facts we don't know yet for one system."""
    return [f for f in FIELDS if system.get(f) is None]
