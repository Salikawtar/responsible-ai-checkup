"""Rule packs: load the YAML files in rules/ and check they are well formed.

This file does NOT decide pass or fail. That is the checker's job (step 4).
Here we only read the rules and refuse any rule that is incomplete, so a typo
in a YAML file is caught by a test and not during the demo.
"""

import hashlib
import json
from pathlib import Path

import yaml

from app.registry import CHOICES, FIELDS

RULES_FOLDER = Path(__file__).resolve().parent.parent / "rules"

# Files in rules/ that are not rule packs.
SUPPORT_FILES = {"questions.yaml", "impact-level.yaml", "review-questions.yaml", "coming-next.yaml"}

# How binding a rule is. Only the first two can ever give "not met".
BINDINGS = ["law", "mandatory_policy", "good_practice", "proposed"]
CAN_FAIL = ["law", "mandatory_policy"]

VERIFICATION_LEVELS = ["official", "secondary"]

# "impact_level" is not typed in by anyone: the app works it out (see impact.py).
COMPUTED_FACTS = {"impact_level"}


_cache = {}


def _read(name):
    """Read one YAML file. The result is remembered until the file changes on disk."""
    path = RULES_FOLDER / name
    stamp = path.stat().st_mtime
    if _cache.get(name, (None, None))[0] != stamp:
        _cache[name] = (stamp, yaml.safe_load(path.read_text(encoding="utf-8")))
    return _cache[name][1]


def load_packs():
    """Read every rule pack, sorted by file name."""
    files = sorted(f.name for f in RULES_FOLDER.glob("*.yaml") if f.name not in SUPPORT_FILES)
    return [_read(name) for name in files]


# ---- "What if" simulations (for the demo) ----------------------------------
# A simulation changes a rule in memory only. The files on disk are untouched.
# It exists to show the "a rule changed" alert without waiting for Parliament.
SIMULATIONS = {
    "c36_law": {
        "rule": "C36-ADM-EXPLANATION",
        "binding": "law",
        "in_force": "2027-01-01",
    },
}
_simulation = None


def set_simulation(name):
    """Switch a simulation on (by name) or off (None)."""
    global _simulation
    _simulation = name if name in SIMULATIONS else None


def active_simulation():
    return _simulation


def all_rules():
    """One flat list of rules. Each rule remembers which pack it came from."""
    rules = []
    for pack in load_packs():
        for rule in pack["rules"]:
            rule = {**rule, "pack": pack["pack"]}
            change = SIMULATIONS.get(_simulation)
            if change and rule["id"] == change["rule"]:
                rule["binding"] = change["binding"]
                rule["source"] = {**rule["source"], "in_force": change["in_force"]}
            rules.append(rule)
    return rules


def fingerprint(rule):
    """A short code that changes whenever the meaning of a rule changes.

    It covers what decides a result: the weight of the rule, when it applies,
    what it requires, and when it came into force. Rewording the explanation
    does not change it.
    """
    core = {
        "binding": rule["binding"],
        "applies_if": rule["applies_if"],
        "applies_if_any": rule.get("applies_if_any"),
        "requirement": rule["requirement"],
        "in_force": str(rule["source"].get("in_force")),
    }
    return hashlib.sha1(json.dumps(core, sort_keys=True, default=str).encode()).hexdigest()[:12]


def load_questions():
    return _read("questions.yaml")


def load_review_questions():
    return _read("review-questions.yaml")


def load_coming_next():
    return _read("coming-next.yaml")["coming_next"]


def load_impact_config():
    return _read("impact-level.yaml")


def condition_problems(conditions):
    """Check one applies_if block. Returns a list of problems (empty means fine).

    A condition can be written four ways:
        province: ON                      equals
        employee_count: ">= 25"           at least
        province: {in: [BC, AB]}          one of
        province: {not_in: [QC, BC, AB]}  none of
    """
    problems = []
    for fact, wanted in (conditions or {}).items():
        if fact not in FIELDS and fact not in COMPUTED_FACTS:
            problems.append(f"unknown fact '{fact}'")
            continue
        if isinstance(wanted, dict):
            if set(wanted) - {"in", "not_in"} or len(wanted) != 1:
                problems.append(f"'{fact}' must use exactly one of: in, not_in")
                continue
            values = next(iter(wanted.values()))
        elif isinstance(wanted, str) and wanted.startswith(">="):
            if not wanted[2:].strip().isdigit():
                problems.append(f"'{fact}' has a bad number in '{wanted}'")
            continue
        else:
            values = [wanted]
        for value in values:
            if fact in CHOICES and value not in CHOICES[fact]:
                problems.append(f"'{fact}' cannot be '{value}'")
            # The value must be the right kind for the fact. This catches a YAML trap:
            # an unquoted ON, YES or NO is read as true or false, not as text.
            kind = FIELDS.get(fact, int)
            if type(value) is not kind:
                problems.append(f"'{fact}' needs a {kind.__name__} value, got {value!r} (put text in quotes)")
    return problems


def facts_used(rule):
    """Every fact a rule needs in order to be checked."""
    facts = set(rule.get("applies_if") or {})
    for option in rule.get("applies_if_any") or []:
        facts |= set(option)
    facts |= set(rule.get("requirement") or {})
    return facts - COMPUTED_FACTS


def rule_problems(rule):
    """Check one rule. Returns a list of problems (empty means the rule is well formed)."""
    problems = []
    for key in ("id", "title", "binding", "source", "verification", "applies_if", "requirement", "follow_up", "explain", "fix"):
        if key not in rule:
            problems.append(f"missing '{key}'")
    if problems:
        return problems

    for key in ("title", "explain", "fix"):
        for lang in ("en", "fr"):
            if not str(rule[key].get(lang, "")).strip():
                problems.append(f"'{key}' has no {lang} text")

    if rule["binding"] not in BINDINGS:
        problems.append(f"binding must be one of {BINDINGS}")
    if rule["binding"] in CAN_FAIL and not rule["source"].get("in_force"):
        problems.append("a rule that is in force needs an in_force date")
    if rule["binding"] == "proposed" and rule["source"].get("in_force"):
        problems.append("a proposed rule cannot have an in_force date")
    for key in ("name", "url"):
        if not rule["source"].get(key):
            problems.append(f"source has no {key}")
    if rule["verification"].get("level") not in VERIFICATION_LEVELS:
        problems.append(f"verification level must be one of {VERIFICATION_LEVELS}")

    problems += condition_problems(rule["applies_if"])
    for option in rule.get("applies_if_any") or []:
        problems += condition_problems(option)
    problems += condition_problems(rule["requirement"])

    # Every fact the rule REQUIRES must come with a reason for asking, in both languages.
    explained = {item["fact"]: item for item in rule["follow_up"]}
    for fact in rule["requirement"]:
        if fact not in explained:
            problems.append(f"no follow_up for required fact '{fact}'")
    for fact, item in explained.items():
        if fact not in FIELDS:
            problems.append(f"follow_up uses unknown fact '{fact}'")
        for lang in ("en", "fr"):
            if not str(item.get("why", {}).get(lang, "")).strip():
                problems.append(f"follow_up for '{fact}' has no {lang} reason")
    return problems
