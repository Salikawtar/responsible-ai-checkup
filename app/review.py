"""The human reviewer: a person has the final word on every finding.

The checker proposes a result. A reviewer then, for each finding:

    accept   "I agree with this result."
    change   "The result should be different." (a comment is required)
    reject   "Set this finding aside." (a comment is required)

A review does not last forever. It goes stale, and must be done again, when
    - the result changed (for example a fact was corrected), or
    - the rule itself changed (for example a bill became law).

This file also remembers what the rules looked like at the last check, so the
app can say "a rule changed since you checked this system".
"""

from datetime import datetime, timezone

from app import checker, rules

DECISIONS = ["accept", "change", "reject"]

# A reviewer can only choose results that make sense for the rule's weight.
# A bill can never be marked "not met", even by a person.
ALLOWED_RESULTS = {
    "law": ["met", "partly_met", "not_met", "unable", "not_applicable"],
    "mandatory_policy": ["met", "partly_met", "not_met", "unable", "not_applicable"],
    "good_practice": ["met", "suggested", "unable", "not_applicable"],
    "proposed": ["ready", "coming", "unable", "not_applicable"],
}


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _rule(rule_id):
    return next(rule for rule in rules.all_rules() if rule["id"] == rule_id)


# ---- Reviews ---------------------------------------------------------------

def record(system, rule_id, who, decision, comment="", new_status=None):
    """Save one review on a system. Returns the review. Raises ValueError with a short code if it is not valid."""
    who, comment = (who or "").strip(), (comment or "").strip()
    rule = _rule(rule_id)
    current = checker.check_rule(system, rule)["status"]

    if not who:
        raise ValueError("no_name")
    if decision not in DECISIONS:
        raise ValueError("bad_decision")
    if decision != "accept" and not comment:
        raise ValueError("no_comment")           # disagreeing needs a reason
    if decision == "change":
        if new_status not in ALLOWED_RESULTS[rule["binding"]] or new_status == current:
            raise ValueError("bad_result")
    else:
        new_status = None

    review = {
        "decision": decision, "new_status": new_status, "comment": comment, "who": who, "when": _now(),
        "status_at_review": current,                 # what the checker said when the person reviewed it
        "fingerprint": rules.fingerprint(rule),      # what the rule looked like at that moment
    }
    system.setdefault("reviews", {})[rule_id] = review
    system.pop("signed_off", None)                   # any new review reopens the sign-off
    return review


def is_stale(review, current_status, rule):
    """A review is stale when the result or the rule changed after it was made."""
    return review["status_at_review"] != current_status or review["fingerprint"] != rules.fingerprint(rule)


def fresh_review(system, finding):
    """The review for a finding, if there is one and it is still valid."""
    review = (system.get("reviews") or {}).get(finding["rule"]["id"])
    if review and not is_stale(review, finding["status"], finding["rule"]):
        return review
    return None


def has_stale_review(system, finding):
    review = (system.get("reviews") or {}).get(finding["rule"]["id"])
    return bool(review) and is_stale(review, finding["status"], finding["rule"])


def effective_status(system, finding):
    """The result after the reviewer's decision. This is what the report shows."""
    review = fresh_review(system, finding)
    if review and review["decision"] == "change":
        return review["new_status"]
    if review and review["decision"] == "reject":
        return "set_aside"
    return finding["status"]


def progress(system, findings):
    """How many findings need a review, and how many have one."""
    to_review = [f for f in findings if f["status"] != "not_applicable"]
    done = [f for f in to_review if fresh_review(system, f)]
    return {"done": len(done), "total": len(to_review)}


def sign_off(system, who):
    """Sign the report. Only possible when every finding that applies has been reviewed."""
    who = (who or "").strip()
    if not who:
        raise ValueError("no_name")
    state = progress(system, checker.run_check(system)["findings"])
    if state["done"] < state["total"]:
        raise ValueError("not_all_reviewed")
    system["signed_off"] = {"who": who, "when": _now()}
    return system["signed_off"]


def is_signed_off(system, findings):
    """A sign-off only counts while every review behind it is still valid."""
    state = progress(system, findings)
    return bool(system.get("signed_off")) and state["done"] == state["total"]


# ---- "A rule changed" ------------------------------------------------------

def take_snapshot(system):
    """Remember each rule's fingerprint and result at the moment of a check."""
    check = checker.run_check(system)
    system["last_check"] = {
        "when": _now(),
        "fingerprints": {f["rule"]["id"]: rules.fingerprint(f["rule"]) for f in check["findings"]},
        "statuses": {f["rule"]["id"]: f["status"] for f in check["findings"]},
        "bindings": {f["rule"]["id"]: f["rule"]["binding"] for f in check["findings"]},
    }
    return system["last_check"]


def rule_changes(system):
    """Rules that changed since this system was last checked, and what it does to the result.

    Each item: {"rule", "kind": "changed" or "new", "old_binding", "new_binding", "old_status", "new_status"}.
    A system that was never checked has nothing to compare, so the list is empty.
    """
    last = system.get("last_check")
    if not last:
        return []
    changes = []
    for finding in checker.run_check(system)["findings"]:
        rule = finding["rule"]
        old = last["fingerprints"].get(rule["id"])
        if old == rules.fingerprint(rule):
            continue
        if finding["status"] == "not_applicable" and last["statuses"].get(rule["id"], "not_applicable") == "not_applicable":
            continue                                   # the rule is not about this system, before or after
        changes.append({
            "rule": rule, "kind": "new" if old is None else "changed",
            "old_binding": last.get("bindings", {}).get(rule["id"]), "new_binding": rule["binding"],
            "old_status": last["statuses"].get(rule["id"]), "new_status": finding["status"],
        })
    return changes
