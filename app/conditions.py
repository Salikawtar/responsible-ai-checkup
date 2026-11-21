"""Conditions: decide whether a rule's conditions are true, false, or not known yet.

A rule's `applies_if` is a small list of conditions, for example:
    province: ON
    employee_count: ">= 25"

For each condition there are three possible answers, not two:
    True   the fact matches
    False  the fact does not match
    None   we don't know the fact yet, so we can't say

Keeping "don't know" separate from "no" is what lets the app ask a follow-up
question instead of guessing.
"""

from app import impact


def get_fact(system, fact):
    """Read one fact. The impact level is not stored: it is worked out from other facts."""
    if fact == "impact_level":
        return impact.estimate(system)["level"]
    return system.get(fact)


def check_one(value, wanted):
    """Compare one fact with what a rule wants. Returns True, False or None (unknown)."""
    if value is None:
        return None
    if isinstance(wanted, dict):
        if "in" in wanted:
            return value in wanted["in"]
        return value not in wanted["not_in"]
    if isinstance(wanted, str) and wanted.startswith(">="):
        return value >= int(wanted[2:])
    return value == wanted


def check_all(system, conditions):
    """All conditions must be true. One false makes it false. Otherwise unknown wins."""
    answers = [check_one(get_fact(system, fact), wanted) for fact, wanted in (conditions or {}).items()]
    if False in answers:
        return False
    if None in answers:
        return None
    return True


def check_any(system, options):
    """At least one option must be true. If there are no options, that counts as true."""
    if not options:
        return True
    answers = [check_all(system, option) for option in options]
    if True in answers:
        return True
    if None in answers:
        return None
    return False


def rule_applies(system, rule):
    """Does this rule apply to this system? True, False, or None when we can't tell yet."""
    answers = [check_all(system, rule["applies_if"]), check_any(system, rule.get("applies_if_any"))]
    if False in answers:
        return False
    if None in answers:
        return None
    return True


def unknown_facts_in(system, conditions):
    """The facts in a block of conditions that we don't know yet."""
    missing = []
    for fact in conditions or {}:
        if get_fact(system, fact) is None:
            if fact == "impact_level":
                # The level can't be asked directly. Ask for the answers it is built from.
                missing += impact.estimate(system)["missing"]
            else:
                missing.append(fact)
    return missing
