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
# Rules may only use facts listed here. Facts are grouped so the screen stays readable.
GROUPS = {
    # What the tool is and who runs it
    "about": {
        "sector": str,                  # employment, retail, public_services...
        "org_type": str,                # private_business, federal_government, provincial_public
        "province": str,                # ON, QC... (None for federal)
        "employee_count": int,
        "federally_regulated": bool,    # bank, airline, telecom...
        "whose_info": str,              # customers, job_applicants, employees, public
        "decides_about_people": bool,   # does it rank, approve or reject people?
        "uses_personal_info": bool,
        "is_generative": bool,          # does it write text or images?
        "talks_to_public": bool,        # do members of the public chat with it?
        "fully_automated": bool,        # no person takes a real part in the decision
        "advertises_jobs_publicly": bool,
    },
    # How much is at stake (used to estimate the impact level)
    "impact": {
        "affects_rights_or_money": bool,
        "reversibility": str,           # easy, possible, hard, irreversible
        "data_sensitivity": str,        # none, personal, sensitive
        "serves_vulnerable_people": bool,
    },
    # What the organization already has in place
    "in_place": {
        "posting_discloses_ai": bool,
        "human_review_available": bool,
        "privacy_officer_named": bool,
        "consent_for_ai_use": bool,
        "safeguards_in_place": bool,
        "privacy_policy_public": bool,
        "informs_of_automated_decision": bool,
        "discloses_ai_to_users": bool,
        "explains_decisions_on_request": bool,
        "aia_completed": bool,
        "notice_given": bool,
        "explanation_provided": bool,
        "bias_tested": bool,
        "peer_reviewed": bool,
        "human_makes_final_decision": bool,
        "recourse_available": bool,
    },
}

# One flat list of all facts, built from the groups above.
FIELDS = {name: kind for group in GROUPS.values() for name, kind in group.items()}

# Text facts that only accept a fixed list of answers.
CHOICES = {
    "org_type": ["private_business", "federal_government", "provincial_public"],
    "whose_info": ["customers", "job_applicants", "employees", "public"],
    "reversibility": ["easy", "possible", "hard", "irreversible"],
    "data_sensitivity": ["none", "personal", "sensitive"],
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
    if field in CHOICES and value not in CHOICES[field]:
        raise ValueError(f"{field} must be one of: {', '.join(CHOICES[field])}")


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


def add_system(systems, name, description, facts, sources, quotes=None):
    """Add a new system card built from an intake. Returns the new card.

    `sources` says where each fact came from: "description", "guessed" or "answer".
    """
    for field, value in facts.items():
        check_value(field, value)
    base = "".join(c if c.isalnum() else "-" for c in name.lower()).strip("-") or "system"
    system_id, n = base, 2
    while get_system(systems, system_id):
        system_id, n = f"{base}-{n}", n + 1
    system = {"id": system_id, "name": name, "description": {"en": description, "fr": description}}
    for field in FIELDS:
        system[field] = facts.get(field)
    system["sources"] = dict(sources)
    system["quotes"] = dict(quotes or {})     # the words from the description that support a fact
    systems.append(system)
    return system
