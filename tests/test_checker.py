"""The expected results, written BEFORE the checker (test-first).

Each test describes a tool and says what the report must show.
"""

from app import checker, registry, rules


def card(**facts):
    """A system card where every fact is unknown, except the ones given."""
    return {**{f: None for f in registry.FIELDS}, "id": "test", "name": "Test", **facts}


def status_of(system, rule_id):
    return next(f for f in checker.run_check(system)["findings"] if f["rule"]["id"] == rule_id)["status"]


def finding_for(system, rule_id):
    return next(f for f in checker.run_check(system)["findings"] if f["rule"]["id"] == rule_id)


HIREFAST = dict(sector="employment", org_type="private_business", province="ON", federally_regulated=False,
                whose_info="job_applicants", decides_about_people=True, uses_personal_info=True,
                is_generative=False, talks_to_public=False, affects_rights_or_money=True)

LOANQUICK = dict(sector="finance", org_type="private_business", province="QC", federally_regulated=False,
                 whose_info="customers", decides_about_people=True, uses_personal_info=True, is_generative=False,
                 fully_automated=True, affects_rights_or_money=True, reversibility="possible",
                 data_sensitivity="sensitive", serves_vulnerable_people=True, human_makes_final_decision=False,
                 informs_of_automated_decision=True, human_review_available=False,
                 explains_decisions_on_request=False)

BENEFITCHECK = dict(sector="public_services", org_type="federal_government", whose_info="public",
                    decides_about_people=True, uses_personal_info=True, fully_automated=False,
                    affects_rights_or_money=True, reversibility="possible", data_sensitivity="sensitive",
                    serves_vulnerable_people=True, human_makes_final_decision=True, recourse_available=True)


# ---- HireFast: the Ontario job posting rule --------------------------------

def test_hirefast_not_met_when_postings_do_not_mention_ai():
    system = card(**HIREFAST, employee_count=300, advertises_jobs_publicly=True, posting_discloses_ai=False)
    assert status_of(system, "ON-ESA-AI-DISCLOSURE") == "not_met"


def test_hirefast_met_when_postings_mention_ai():
    system = card(**HIREFAST, employee_count=300, advertises_jobs_publicly=True, posting_discloses_ai=True)
    assert status_of(system, "ON-ESA-AI-DISCLOSURE") == "met"


def test_a_small_employer_is_not_applicable_not_failed():
    system = card(**HIREFAST, employee_count=12, advertises_jobs_publicly=True, posting_discloses_ai=False)
    finding = finding_for(system, "ON-ESA-AI-DISCLOSURE")
    assert finding["status"] == "not_applicable"
    assert [e["fact"] for e in finding["ruled_out_by"]] == ["employee_count"]


def test_unknown_employee_count_is_cannot_tell_and_says_what_is_missing():
    system = card(**HIREFAST, advertises_jobs_publicly=True, posting_discloses_ai=False)
    finding = finding_for(system, "ON-ESA-AI-DISCLOSURE")
    assert finding["status"] == "unable"
    assert finding["missing"] == ["employee_count"]


def test_rule_applies_but_requirement_unknown_is_cannot_tell():
    system = card(**HIREFAST, employee_count=300, advertises_jobs_publicly=True)
    finding = finding_for(system, "ON-ESA-AI-DISCLOSURE")
    assert finding["status"] == "unable"
    assert finding["missing"] == ["posting_discloses_ai"]


def test_federal_privacy_law_is_not_applicable_to_hirefast_applicants():
    system = card(**HIREFAST)
    for rule_id in ("PIPEDA-ACCOUNTABILITY", "PIPEDA-CONSENT", "PIPEDA-SAFEGUARDS", "PIPEDA-OPENNESS"):
        assert status_of(system, rule_id) == "not_applicable"


# ---- LoanQuick: Quebec automated decisions ---------------------------------

def test_loanquick_one_met_two_not_met_one_coming():
    system = card(**LOANQUICK)
    assert status_of(system, "QC-12.1-INFORM") == "met"
    assert status_of(system, "QC-12.1-HUMAN-REVIEW") == "not_met"
    assert status_of(system, "QC-12.1-EXPLAIN") == "not_met"
    assert status_of(system, "C36-ADM-EXPLANATION") == "coming"
    assert checker.run_check(system)["counts"] == {"met": 1, "not_met": 2, "coming": 1, "not_applicable": 13}


# ---- Labels: only laws and mandatory policies can fail ---------------------

def test_a_proposed_rule_is_never_not_met():
    system = card(**LOANQUICK)
    assert status_of(system, "C36-ADM-EXPLANATION") == "coming"
    system["explains_decisions_on_request"] = True
    assert status_of(system, "C36-ADM-EXPLANATION") == "ready"


def test_good_practice_is_suggested_never_not_met():
    chatbot = dict(sector="retail", org_type="private_business", province="ON", is_generative=True, talks_to_public=True)
    assert status_of(card(**chatbot, discloses_ai_to_users=False), "OPC-GENAI-DISCLOSE") == "suggested"
    assert status_of(card(**chatbot, discloses_ai_to_users=True), "OPC-GENAI-DISCLOSE") == "met"


def test_no_rule_that_cannot_fail_ever_shows_not_met():
    for facts in (HIREFAST, LOANQUICK, BENEFITCHECK):
        for finding in checker.run_check(card(**facts))["findings"]:
            if finding["rule"]["binding"] not in rules.CAN_FAIL:
                assert finding["status"] != "not_met"


# ---- BenefitCheck: federal rules and the impact level ----------------------

def test_benefitcheck_level_3_rules():
    system = card(**BENEFITCHECK)
    assert checker.run_check(system)["impact"]["level"] == 3
    assert status_of(system, "DADM-HUMAN-DECISION") == "met"       # an officer decides
    assert status_of(system, "DADM-RECOURSE") == "met"
    assert status_of(system, "DADM-AIA") == "unable"               # not answered yet
    assert status_of(system, "DADM-NOTICE") == "unable"
    assert status_of(system, "ON-ESA-AI-DISCLOSURE") == "not_applicable"


def test_a_level_rule_waits_when_the_impact_level_is_unknown():
    system = card(org_type="federal_government", decides_about_people=True)
    finding = finding_for(system, "DADM-PEER-REVIEW")
    assert finding["status"] == "unable"
    assert "reversibility" in finding["missing"]


# ---- Evidence: every finding says what it rests on -------------------------

def test_a_finding_shows_its_evidence_and_where_each_fact_came_from():
    system = card(**HIREFAST, employee_count=300, advertises_jobs_publicly=True, posting_discloses_ai=False)
    system["sources"] = {"employee_count": "answer", "posting_discloses_ai": "answer", "province": "description"}
    finding = finding_for(system, "ON-ESA-AI-DISCLOSURE")
    evidence = {e["fact"]: e for e in finding["evidence"]}
    assert evidence["posting_discloses_ai"] == {"fact": "posting_discloses_ai", "value": False, "source": "answer", "part": "requirement"}
    assert evidence["province"]["source"] == "description"
    assert evidence["sector"]["source"] == "recorded"            # no source noted
    assert finding["confidence"] == "high"


def test_a_guessed_fact_lowers_confidence():
    system = card(**HIREFAST, employee_count=300, advertises_jobs_publicly=True, posting_discloses_ai=False)
    system["sources"] = {"employee_count": "guessed"}
    assert finding_for(system, "ON-ESA-AI-DISCLOSURE")["confidence"] == "check"


# ---- Partly met ------------------------------------------------------------

def test_partly_met_when_a_rule_asks_two_things_and_one_is_done():
    rule = {**rules.all_rules()[0], "id": "TWO-THINGS", "binding": "law", "applies_if": {"decides_about_people": True},
            "requirement": {"notice_given": True, "recourse_available": True}}
    system = card(decides_about_people=True, notice_given=True, recourse_available=False)
    assert checker.check_rule(system, rule)["status"] == "partly_met"
    system["notice_given"] = False
    assert checker.check_rule(system, rule)["status"] == "not_met"


# ---- Two passes: what the answers changed ----------------------------------

def test_two_passes_show_what_the_follow_up_answers_settled():
    system = card(**HIREFAST, employee_count=300, advertises_jobs_publicly=True, posting_discloses_ai=False)
    system["sources"] = {**{f: "description" for f in HIREFAST},
                         "employee_count": "answer", "advertises_jobs_publicly": "answer", "posting_discloses_ai": "answer"}
    changes = checker.changes_from_answers(system)
    assert {"rule": "ON-ESA-AI-DISCLOSURE", "before": "unable", "after": "not_met"} in changes


# ---- Coverage note: no false "all clear" -----------------------------------

def test_coverage_note_lists_what_was_not_checked():
    not_checked = [item["id"] for item in checker.run_check(card(**LOANQUICK))["coverage"]["not_checked"]]
    assert "quebec-privacy-general" in not_checked
    assert "financial-sector" in not_checked
    assert "privacy-act" not in not_checked                       # federal government only


def test_human_rights_questions_are_listed_for_tools_that_decide_about_people():
    assert len(checker.run_check(card(**LOANQUICK))["review_questions"]) == 4
    assert checker.run_check(card(decides_about_people=False))["review_questions"] == []


def test_every_rule_gets_exactly_one_finding():
    for facts in (HIREFAST, LOANQUICK, BENEFITCHECK, {}):
        result = checker.run_check(card(**facts))
        assert len(result["findings"]) == 17
        assert sum(result["counts"].values()) == 17
        assert all(f["status"] in checker.STATUSES for f in result["findings"])
