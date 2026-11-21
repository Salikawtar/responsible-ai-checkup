import pytest

from app import checker, report, review, rules

from tests.test_checker import LOANQUICK, card


@pytest.fixture(autouse=True)
def no_simulation():
    rules.set_simulation(None)
    yield
    rules.set_simulation(None)


def loanquick():
    system = card(**LOANQUICK)
    system["name"] = "LoanQuick"
    return system


def cards(system, lang="en"):
    return {c["id"]: c for group in report.build_report(system, lang)["groups"] for c in group["cards"]}


# ---- Reviews ---------------------------------------------------------------

def test_accepting_keeps_the_result_and_records_who_and_when():
    system = loanquick()
    made = review.record(system, "QC-12.1-HUMAN-REVIEW", "Kawtar", "accept")
    assert (made["who"], made["decision"], made["status_at_review"]) == ("Kawtar", "accept", "not_met")
    assert made["when"]
    assert cards(system)["QC-12.1-HUMAN-REVIEW"]["status"] == "not_met"
    assert cards(system)["QC-12.1-HUMAN-REVIEW"]["review"]["decision_label"] == "Accepted"


def test_changing_a_result_needs_a_comment_and_shows_the_new_result():
    system = loanquick()
    with pytest.raises(ValueError, match="no_comment"):
        review.record(system, "QC-12.1-HUMAN-REVIEW", "Kawtar", "change", "", "met")
    review.record(system, "QC-12.1-HUMAN-REVIEW", "Kawtar", "change", "A review desk opened on Nov 15.", "met")
    shown = cards(system)["QC-12.1-HUMAN-REVIEW"]
    assert shown["status"] == "met"
    assert shown["checker_status"] == "not_met"            # the trace of what the checker said is kept
    assert shown["fix"] is None                             # nothing left to fix


def test_setting_a_finding_aside_needs_a_comment():
    system = loanquick()
    with pytest.raises(ValueError, match="no_comment"):
        review.record(system, "QC-12.1-EXPLAIN", "Kawtar", "reject")
    review.record(system, "QC-12.1-EXPLAIN", "Kawtar", "reject", "Out of scope for this review.")
    assert cards(system)["QC-12.1-EXPLAIN"]["status"] == "set_aside"


def test_a_review_needs_a_name():
    with pytest.raises(ValueError, match="no_name"):
        review.record(loanquick(), "QC-12.1-INFORM", "  ", "accept")


def test_even_a_reviewer_cannot_mark_a_bill_as_not_met():
    system = loanquick()
    assert "not_met" not in review.ALLOWED_RESULTS["proposed"]
    with pytest.raises(ValueError, match="bad_result"):
        review.record(system, "C36-ADM-EXPLANATION", "Kawtar", "change", "It should fail.", "not_met")


def test_the_report_counts_follow_the_reviewer():
    system = loanquick()
    review.record(system, "QC-12.1-HUMAN-REVIEW", "Kawtar", "change", "A review desk exists.", "met")
    data = report.build_report(system, "en")
    assert data["summary"] == "LoanQuick: 4 rule(s) apply. 1 not met, 1 coming, 2 met."


def test_a_review_goes_stale_when_the_result_changes():
    system = loanquick()
    review.record(system, "QC-12.1-HUMAN-REVIEW", "Kawtar", "accept")
    system["human_review_available"] = True                 # the business fixed it
    shown = cards(system)["QC-12.1-HUMAN-REVIEW"]
    assert shown["status"] == "met" and shown["review"] is None and shown["review_stale"] is True


# ---- Progress and sign-off -------------------------------------------------

def test_progress_counts_only_findings_that_apply():
    system = loanquick()
    assert report.build_report(system, "en")["progress"] == {"done": 0, "total": 4}
    review.record(system, "QC-12.1-INFORM", "Kawtar", "accept")
    assert report.build_report(system, "en")["progress"] == {"done": 1, "total": 4}


def test_sign_off_only_when_everything_that_applies_is_reviewed():
    system = loanquick()
    review.record(system, "QC-12.1-INFORM", "Kawtar", "accept")
    with pytest.raises(ValueError, match="not_all_reviewed"):
        review.sign_off(system, "Kawtar")
    for rule_id in ("QC-12.1-HUMAN-REVIEW", "QC-12.1-EXPLAIN", "C36-ADM-EXPLANATION"):
        review.record(system, rule_id, "Kawtar", "accept")
    review.sign_off(system, "Kawtar")
    assert report.build_report(system, "en")["signed_off"]["who"] == "Kawtar"


def test_a_new_review_or_a_stale_one_reopens_the_sign_off():
    system = loanquick()
    for rule_id in ("QC-12.1-INFORM", "QC-12.1-HUMAN-REVIEW", "QC-12.1-EXPLAIN", "C36-ADM-EXPLANATION"):
        review.record(system, rule_id, "Kawtar", "accept")
    review.sign_off(system, "Kawtar")
    system["human_review_available"] = True                 # a fact changes after sign-off
    assert report.build_report(system, "en")["signed_off"] is None


# ---- A rule changed --------------------------------------------------------

def test_fingerprint_changes_with_the_meaning_not_the_wording():
    rule = rules.all_rules()[0]
    assert rules.fingerprint(rule) == rules.fingerprint({**rule, "explain": {"en": "new words", "fr": "nouveaux mots"}})
    assert rules.fingerprint(rule) != rules.fingerprint({**rule, "binding": "proposed"})
    assert rules.fingerprint(rule) != rules.fingerprint({**rule, "requirement": {"notice_given": True}})


def test_no_alert_when_nothing_changed_or_when_never_checked():
    system = loanquick()
    assert review.rule_changes(system) == []                # never checked: nothing to compare
    review.take_snapshot(system)
    assert review.rule_changes(system) == []


def test_alert_when_bill_c36_becomes_law():
    system = loanquick()
    review.take_snapshot(system)
    rules.set_simulation("c36_law")
    changes = review.rule_changes(system)
    assert len(changes) == 1
    change = changes[0]
    assert change["rule"]["id"] == "C36-ADM-EXPLANATION"
    assert (change["old_binding"], change["new_binding"]) == ("proposed", "law")
    assert (change["old_status"], change["new_status"]) == ("coming", "not_met")


def test_the_alert_appears_in_the_report_in_both_languages():
    system = loanquick()
    review.take_snapshot(system)
    rules.set_simulation("c36_law")
    change = report.build_report(system, "fr")["rule_changes"][0]
    assert (change["old_binding"], change["new_binding"]) == ("Proposé, pas encore en vigueur", "Loi en vigueur")
    assert (change["old_status"], change["new_status"]) == ("À venir, préparez-vous", "Non respectée")


def test_a_rule_change_makes_the_old_review_stale_and_rechecking_clears_the_alert():
    system = loanquick()
    review.take_snapshot(system)
    review.record(system, "C36-ADM-EXPLANATION", "Kawtar", "accept")
    rules.set_simulation("c36_law")
    assert cards(system)["C36-ADM-EXPLANATION"]["review_stale"] is True
    review.take_snapshot(system)                             # "re-check and update"
    assert review.rule_changes(system) == []


def test_a_tool_the_changed_rule_is_not_about_gets_no_alert():
    federal = card(org_type="federal_government", decides_about_people=True)
    review.take_snapshot(federal)
    rules.set_simulation("c36_law")
    assert review.rule_changes(federal) == []


def test_the_simulated_law_is_still_a_well_formed_rule():
    rules.set_simulation("c36_law")
    for rule in rules.all_rules():
        assert rules.rule_problems(rule) == [], rule["id"]
    assert checker.STATUSES
