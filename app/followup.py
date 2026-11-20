"""Follow-up questions: work out what to ask, and only that.

The app never asks every question. It asks in two rounds:

    Round 1  "Is this rule about you?"
             Facts that decide whether a rule applies (province, number of employees...).
    Round 2  "Did you do what it asks?"
             Facts a rule requires, but only for rules we now know apply.

A rule that is already ruled out (for example an Ontario rule for a Quebec business)
never produces a question.
"""

from app import conditions, impact, rules


def _add(found, fact, rule, round_number):
    """Remember that a fact is needed, and which rules need it."""
    entry = found.setdefault(fact, {"fact": fact, "round": round_number, "rules": [], "why": None})
    entry["round"] = min(entry["round"], round_number)
    if rule and rule["id"] not in entry["rules"]:
        entry["rules"].append(rule["id"])
        for item in rule.get("follow_up", []):
            if item["fact"] == fact and entry["why"] is None:
                entry["why"] = item["why"]


def questions_to_ask(system):
    """List the questions worth asking for this system, most important first.

    Each item: {"fact", "round", "rules", "why", "question"}.
    """
    found = {}

    for rule in rules.all_rules():
        applies = conditions.rule_applies(system, rule)
        if applies is False:
            continue                      # ruled out: nothing to ask

        if applies is None:
            # Round 1: we can't tell yet whether the rule applies.
            for fact in conditions.unknown_facts_in(system, rule["applies_if"]):
                _add(found, fact, rule, 1)
            for option in rule.get("applies_if_any") or []:
                if conditions.check_all(system, option) is None:
                    for fact in conditions.unknown_facts_in(system, option):
                        _add(found, fact, rule, 1)
        else:
            # Round 2: the rule applies. Ask what it requires.
            for fact in conditions.unknown_facts_in(system, rule["requirement"]):
                _add(found, fact, rule, 2)

    # The impact level needs its five answers, whatever the rules say.
    for fact in impact.estimate(system)["missing"]:
        _add(found, fact, None, 1)

    wording = rules.load_questions()
    questions = [{**entry, "question": wording[entry["fact"]]} for entry in found.values()]
    # Round 1 first. Inside a round, facts needed by more rules come first.
    questions.sort(key=lambda q: (q["round"], -len(q["rules"])))
    return questions


def current_round(system, skip=()):
    """The questions to show now: all of round 1, or round 2 once round 1 is finished.

    `skip` lists facts already asked. A skipped question is never asked twice,
    and it does not hold back round 2.
    """
    questions = [q for q in questions_to_ask(system) if q["fact"] not in skip]
    first = [q for q in questions if q["round"] == 1]
    return first or questions


def rules_that_apply(system):
    """Sort every rule into applies / does not apply / can't tell yet."""
    result = {"applies": [], "not_applicable": [], "unknown": []}
    for rule in rules.all_rules():
        applies = conditions.rule_applies(system, rule)
        key = "applies" if applies else "not_applicable" if applies is False else "unknown"
        result[key].append(rule)
    return result
