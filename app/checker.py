"""The checker: apply every rule to one system and say what the result is.

No AI is used here. The same facts always give the same results, and every
result can be traced back to a rule and to the facts it used.

For each rule the checker asks two questions, in order:

    1. Does the rule apply?        no        -> not_applicable
                                   can't say -> unable (and it lists what is missing)
    2. Is the requirement true?    yes       -> met
                                   no        -> not_met
                                   partly    -> partly_met
                                   can't say -> unable

Only a law or a mandatory policy can come out "not_met". The same "no" is shown
more gently for the other two labels:

    good practice   no -> suggested      (worth doing, not required)
    proposed bill   no -> coming         (not law yet, get ready)
                    yes -> ready
"""

from app import conditions, impact, rules

STATUSES = ["met", "partly_met", "not_met", "unable", "suggested", "coming", "ready", "not_applicable"]


def _evidence(system, rule):
    """The facts a finding rests on, each with its value and where it came from."""
    sources = system.get("sources") or {}
    blocks = [("applies_if", rule["applies_if"]), ("requirement", rule["requirement"])]
    for option in rule.get("applies_if_any") or []:
        blocks.insert(1, ("applies_if", option))

    evidence, seen = [], set()
    for part, block in blocks:
        for fact in block:
            if fact in seen or fact == "impact_level":
                continue
            seen.add(fact)
            value = system.get(fact)
            if value is not None:
                evidence.append({"fact": fact, "value": value, "source": sources.get(fact, "recorded"), "part": part})
    return evidence


def _ruled_out_by(system, rule):
    """For a rule that does not apply: the facts that rule it out."""
    out = []
    for fact, wanted in rule["applies_if"].items():
        if conditions.check_one(conditions.get_fact(system, fact), wanted) is False:
            out.append({"fact": fact, "value": conditions.get_fact(system, fact), "wanted": wanted})
    options = rule.get("applies_if_any") or []
    if options and conditions.check_any(system, options) is False:
        for option in options:
            for fact, wanted in option.items():
                out.append({"fact": fact, "value": conditions.get_fact(system, fact), "wanted": wanted})
    return out


def _missing_for_applicability(system, rule):
    missing = conditions.unknown_facts_in(system, rule["applies_if"])
    for option in rule.get("applies_if_any") or []:
        if conditions.check_all(system, option) is None:
            missing += conditions.unknown_facts_in(system, option)
    return list(dict.fromkeys(missing))            # no duplicates, same order


def check_rule(system, rule):
    """Check one rule against one system. Returns a finding."""
    finding = {"rule": rule, "status": None, "evidence": _evidence(system, rule),
               "missing": [], "ruled_out_by": [], "confidence": None}

    # Question 1: does the rule apply?
    applies = conditions.rule_applies(system, rule)
    if applies is False:
        finding["status"] = "not_applicable"
        finding["ruled_out_by"] = _ruled_out_by(system, rule)
        return finding
    if applies is None:
        finding["status"] = "unable"
        finding["missing"] = _missing_for_applicability(system, rule)
        return finding

    # Question 2: is each thing the rule asks for true?
    answers = [conditions.check_one(system.get(fact), wanted) for fact, wanted in rule["requirement"].items()]
    if all(answer is True for answer in answers):
        outcome = "met"
    elif False not in answers:
        outcome = "unable"
        finding["missing"] = conditions.unknown_facts_in(system, rule["requirement"])
    elif True in answers:
        outcome = "partly_met"
    else:
        outcome = "not_met"

    # How binding the rule is changes how a "no" is shown.
    binding = rule["binding"]
    if binding == "good_practice" and outcome in ("not_met", "partly_met"):
        outcome = "suggested"
    if binding == "proposed":
        outcome = {"met": "ready", "not_met": "coming", "partly_met": "coming"}.get(outcome, outcome)
    finding["status"] = outcome

    # A result that rests on a guessed fact should be double-checked by a person.
    guessed = any(item["source"] == "guessed" for item in finding["evidence"])
    finding["confidence"] = "check" if guessed else "high"
    return finding


def coverage(system):
    """What was checked, and what was not. So nobody reads the report as an all clear."""
    not_checked = [item for item in rules.load_coming_next()
                   if conditions.check_all(system, item["relevant_if"]) is not False]
    return {"checked": [pack["pack"] for pack in rules.load_packs()], "not_checked": not_checked}


def review_questions(system):
    """Human rights questions for a person to review. Not pass or fail."""
    return [q for q in rules.load_review_questions()["questions"]
            if conditions.check_all(system, q["applies_if"]) is True]


def run_check(system):
    """Check every rule. Returns findings, counts, impact level, coverage and review questions."""
    findings = [check_rule(system, rule) for rule in rules.all_rules()]
    counts = {}
    for status in STATUSES:
        n = sum(1 for f in findings if f["status"] == status)
        if n:
            counts[status] = n
    return {
        "findings": findings,
        "counts": counts,
        "impact": impact.estimate(system),
        "coverage": coverage(system),
        "review_questions": review_questions(system),
    }


def before_answers(system):
    """The same system as it was after reading the description, before any follow-up answer."""
    sources = system.get("sources") or {}
    earlier = dict(system)
    for fact, source in sources.items():
        if source == "answer":
            earlier[fact] = None
    return earlier


def changes_from_answers(system):
    """Run the check twice (before and after the answers) and list what the answers settled."""
    before = {f["rule"]["id"]: f["status"] for f in run_check(before_answers(system))["findings"]}
    after = {f["rule"]["id"]: f["status"] for f in run_check(system)["findings"]}
    return [{"rule": rule_id, "before": before[rule_id], "after": after[rule_id]}
            for rule_id in after if before[rule_id] != after[rule_id]]
