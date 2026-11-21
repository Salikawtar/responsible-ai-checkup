"""The report card: turn the checker's findings into something a person can read.

This file builds the report as plain data (titles, sentences, lists) in the
chosen language. It draws nothing on screen. Two things use it:

    report_view.py   shows it in the app (step 5)
    the PDF export   will print the same content (step 7)

Keeping the content here, and the drawing elsewhere, means the screen and the
PDF can never disagree.

No AI writes this report. Every sentence comes from a rule file or a fixed
template, so the same check always produces the same report.
"""

from datetime import date

from app import checker, registry, review, rules
from app.i18n import t

# The report is read top to bottom: what needs attention comes first.
GROUPS = [
    ("attention", ["not_met", "partly_met"]),
    ("unknown", ["unable"]),
    ("ahead", ["coming", "suggested"]),
    ("good", ["met", "ready"]),
    ("set_aside", ["set_aside"]),
    ("not_applicable", ["not_applicable"]),
]

# Results where the report shows what to do about it.
NEEDS_FIX = ["not_met", "partly_met", "coming", "suggested"]


def show_value(value, lang):
    """A fact's value in words: yes / no instead of True / False."""
    if value is True:
        return t("yes", lang)
    if value is False:
        return t("no", lang)
    if value is None:
        return t("unknown", lang)
    return str(value)


def show_wanted(wanted, lang):
    """What a rule wanted, in words. Used to explain why a rule does not apply."""
    if isinstance(wanted, dict):
        key = "report_one_of" if "in" in wanted else "report_none_of"
        return f'{t(key, lang)} {", ".join(next(iter(wanted.values())))}'
    if isinstance(wanted, str) and wanted.startswith(">="):
        return f'{wanted[2:].strip()} {t("report_or_more", lang)}'
    return show_value(wanted, lang)


def _card(finding, system, lang, pack_dates, questions):
    """One rule's card: result, plain explanation, evidence, source, and what to do."""
    rule, status = finding["rule"], finding["status"]
    quotes = system.get("quotes") or {}

    evidence = [{
        "label": t(f'field_{item["fact"]}', lang),
        "value": show_value(item["value"], lang),
        "source": t(f'evidence_{item["source"]}', lang),
        "quote": quotes.get(item["fact"], ""),
        "decides": item["part"] == "requirement",       # the fact that decides met / not met
    } for item in finding["evidence"]]

    reasons = {item["fact"]: item["why"][lang] for item in rule.get("follow_up", [])}
    missing = [{
        "label": t(f"field_{fact}", lang),
        "question": questions[fact][lang],
        "why": reasons.get(fact, ""),
    } for fact in finding["missing"]]

    ruled_out = [
        f'{t("field_" + item["fact"], lang)}: {show_value(item["value"], lang)} '
        f'({t("report_rule_needs", lang)} {show_wanted(item["wanted"], lang)})'
        for item in finding["ruled_out_by"]
    ]

    # The reviewer has the final word: the card shows the result after their decision.
    checker_status = status
    status = review.effective_status(system, finding)
    made = review.fresh_review(system, finding)

    return {
        "id": rule["id"],
        "title": rule["title"][lang],
        "status": status,
        "status_label": t(f"status_{status}", lang),
        "checker_status": checker_status,
        "checker_status_label": t(f"status_{checker_status}", lang),
        "review": made and {**made, "decision_label": t(f'decision_{made["decision"]}', lang)},
        "review_stale": review.has_stale_review(system, finding),
        "allowed_results": [r for r in review.ALLOWED_RESULTS[rule["binding"]] if r != checker_status],
        "binding": rule["binding"],
        "binding_label": t(f'binding_{rule["binding"]}', lang),
        "explain": rule["explain"][lang],
        "evidence": evidence,
        "missing": missing,
        "ruled_out": ruled_out,
        "fix": rule["fix"][lang] if status in NEEDS_FIX else None,
        "source": {
            "name": rule["source"]["name"],
            "citation": rule["source"]["citation"],
            "url": rule["source"]["url"],
            "verification": t(f'verified_{rule["verification"]["level"]}', lang),
            "checked_on": str(pack_dates[rule["pack"]]),
        },
        "confidence": finding["confidence"],
        "confidence_label": t(f'confidence_{finding["confidence"]}', lang) if finding["confidence"] else "",
    }


def _impact_text(system, impact, lang):
    if impact["level"] is None:
        return t("impact_unknown", lang)
    if system.get("org_type") == "federal_government":
        return f'{t("level", lang)} {impact["label"]}'
    return t(f'impact_{impact["label"]}', lang)


def _summary(name, counts, lang):
    """One or two plain sentences at the top. Built from a template, not written by an AI."""
    applies = sum(n for status, n in counts.items() if status != "not_applicable")
    if applies == 0:
        return t("summary_none", lang).format(name=name)
    parts = [f'{counts[status]} {t("summary_" + status, lang)}'
             for status in ("not_met", "partly_met", "unable", "coming", "suggested", "met", "ready", "set_aside") if status in counts]
    return t("summary_main", lang).format(name=name, applies=applies, parts=", ".join(parts))


def build_report(system, lang):
    """Check the system and return the whole report as plain data in one language."""
    check = checker.run_check(system)
    pack_dates = {pack["pack"]: pack["checked_on"] for pack in rules.load_packs()}
    questions = rules.load_questions()
    cards = [_card(finding, system, lang, pack_dates, questions) for finding in check["findings"]]

    groups = []
    for key, statuses in GROUPS:
        members = [card for status in statuses for card in cards if card["status"] == status]
        if members:
            groups.append({"key": key, "title": t(f"group_title_{key}", lang), "cards": members})

    order = [status for _, statuses in GROUPS for status in statuses]
    counts = {}
    for card in cards:
        counts[card["status"]] = counts.get(card["status"], 0) + 1

    changes = [{
        "title": change["rule"]["title"][lang], "kind": change["kind"],
        "old_binding": change["old_binding"] and t(f'binding_{change["old_binding"]}', lang),
        "new_binding": t(f'binding_{change["new_binding"]}', lang),
        "old_status": change["old_status"] and t(f'status_{change["old_status"]}', lang),
        "new_status": t(f'status_{change["new_status"]}', lang),
    } for change in review.rule_changes(system)]

    return {
        "progress": review.progress(system, check["findings"]),
        "signed_off": system.get("signed_off") if review.is_signed_off(system, check["findings"]) else None,
        "rule_changes": changes,
        "last_check": (system.get("last_check") or {}).get("when"),
        "name": system["name"],
        "description": (system.get("description") or {}).get(lang, ""),
        "date": date.today().isoformat(),
        "summary": _summary(system["name"], counts, lang),
        "impact": {"text": _impact_text(system, check["impact"], lang), "note": t("impact_note", lang),
                   "level": check["impact"]["level"]},
        "counts": [{"status": s, "label": t(f"status_{s}", lang), "n": counts[s]} for s in order if s in counts],
        "groups": groups,
        "settled": len(checker.changes_from_answers(system)),
        "not_checked": [item["name"][lang] for item in check["coverage"]["not_checked"]],
        "review_questions": [q[lang] for q in check["review_questions"]],
        "unknown_facts": len(registry.unknown_facts(system)),
        "disclaimer": t("report_disclaimer", lang),
        "check": check,
    }
