from app import i18n, report, registry

from tests.test_checker import BENEFITCHECK, HIREFAST, LOANQUICK, card


def cards(data):
    return {c["id"]: c for group in data["groups"] for c in group["cards"]}


def loanquick():
    system = card(**LOANQUICK)
    system["name"] = "LoanQuick"
    system["sources"] = {"province": "description", "fully_automated": "description", "org_type": "guessed",
                         "human_review_available": "answer", "informs_of_automated_decision": "answer"}
    system["quotes"] = {"province": "our credit union in Quebec"}
    return system


def test_what_needs_attention_comes_first():
    data = report.build_report(loanquick(), "en")
    assert [g["key"] for g in data["groups"]] == ["attention", "ahead", "good", "not_applicable"]
    assert [c["id"] for c in data["groups"][0]["cards"]] == ["QC-12.1-HUMAN-REVIEW", "QC-12.1-EXPLAIN"]


def test_the_summary_sentence_counts_the_rules_that_apply():
    data = report.build_report(loanquick(), "en")
    assert data["summary"] == "LoanQuick: 4 rule(s) apply. 2 not met, 1 coming, 1 met."
    assert data["impact"]["text"] == "High"
    assert [(c["status"], c["n"]) for c in data["counts"]] == [("not_met", 2), ("coming", 1), ("met", 1), ("not_applicable", 13)]


def test_a_fix_is_shown_only_where_there_is_something_to_do():
    by_id = cards(report.build_report(loanquick(), "en"))
    assert by_id["QC-12.1-HUMAN-REVIEW"]["fix"]                   # not met
    assert by_id["C36-ADM-EXPLANATION"]["fix"]                    # coming
    assert by_id["QC-12.1-INFORM"]["fix"] is None                 # met
    assert by_id["ON-ESA-AI-DISCLOSURE"]["fix"] is None           # not applicable


def test_evidence_says_where_each_fact_came_from():
    evidence = {e["label"]: e for e in cards(report.build_report(loanquick(), "en"))["QC-12.1-HUMAN-REVIEW"]["evidence"]}
    assert evidence["Province"]["value"] == "QC"
    assert evidence["Province"]["source"] == "from your description"
    assert evidence["Province"]["quote"] == "our credit union in Quebec"
    assert evidence["Type of organization"]["source"] == "guessed by the AI"
    review = evidence["A person can review the result"]
    assert (review["value"], review["source"], review["decides"]) == ("No", "from your answer", True)


def test_a_guessed_fact_is_flagged_on_the_card():
    card_ = cards(report.build_report(loanquick(), "en"))["QC-12.1-HUMAN-REVIEW"]
    assert card_["confidence"] == "check"
    assert "guessed" in card_["confidence_label"]


def test_a_rule_that_does_not_apply_says_why():
    by_id = cards(report.build_report(loanquick(), "en"))
    assert by_id["ON-ESA-AI-DISCLOSURE"]["ruled_out"][0] == "Province: QC (the rule needs ON)"
    small = card(**HIREFAST, employee_count=12, advertises_jobs_publicly=True)
    small["name"] = "HireFast"
    assert "Number of employees: 12 (the rule needs 25 or more)" in cards(report.build_report(small, "en"))["ON-ESA-AI-DISCLOSURE"]["ruled_out"]


def test_cannot_tell_lists_the_question_to_answer_with_its_reason():
    system = card(**HIREFAST, advertises_jobs_publicly=True)
    system["name"] = "HireFast"
    missing = cards(report.build_report(system, "en"))["ON-ESA-AI-DISCLOSURE"]["missing"]
    assert missing[0]["question"] == "How many employees does the organization have?"
    assert "25 employees" in missing[0]["why"]


def test_every_card_carries_its_source_and_the_date_it_was_checked():
    for c in cards(report.build_report(loanquick(), "en")).values():
        assert c["source"]["name"] and c["source"]["url"].startswith("http")
        assert c["source"]["checked_on"] == "2026-11-20"
        assert c["explain"] and c["binding_label"]


def test_the_report_is_honest_about_its_limits():
    data = report.build_report(loanquick(), "en")
    assert any("Quebec private-sector privacy law" in name for name in data["not_checked"])
    assert len(data["review_questions"]) == 4
    assert "not legal advice" in data["disclaimer"]


def test_the_whole_report_exists_in_french():
    data = report.build_report(loanquick(), "fr")
    assert data["summary"] == "LoanQuick : 4 règle(s) s'appliquent. 2 non respectée(s), 1 à venir, 1 respectée(s)."
    assert data["impact"]["text"] == "Élevé"
    by_id = cards(data)
    assert by_id["QC-12.1-HUMAN-REVIEW"]["status_label"] == "Non respectée"
    assert by_id["ON-ESA-AI-DISCLOSURE"]["ruled_out"][0] == "Province: QC (la règle exige ON)"
    assert data["groups"][0]["title"] == "À corriger"


def test_federal_tools_show_a_level_number():
    system = card(**BENEFITCHECK)
    system["name"] = "BenefitCheck"
    assert report.build_report(system, "en")["impact"]["text"] == "Level 3"


def test_a_tool_no_rule_applies_to_still_gets_an_honest_report():
    system = card(sector="agriculture", org_type="private_business", province="SK", uses_personal_info=False,
                  decides_about_people=False, is_generative=False, talks_to_public=False)
    system["name"] = "CropWatch"
    data = report.build_report(system, "en")
    assert data["summary"].startswith("CropWatch: none of the rules in this app apply")
    assert data["not_checked"]                                    # never an empty "all clear"


def test_no_report_label_is_missing_in_either_language():
    for lang in ("en", "fr"):
        data = report.build_report(loanquick(), lang)
        texts = [data["summary"], data["disclaimer"]] + [g["title"] for g in data["groups"]]
        for c in cards(data).values():
            texts += [c["status_label"], c["binding_label"], c["confidence_label"]] + [e["source"] for e in c["evidence"]]
        for text in texts:
            assert not any(text.startswith(prefix) for prefix in ("status_", "group_title_", "evidence_", "confidence_", "summary_", "report_"))


def test_quotes_are_kept_when_a_system_is_added():
    systems = registry.load_demo_systems()
    system = registry.add_system(systems, "X", "text", {"province": "QC"}, {"province": "description"}, quotes={"province": "in Quebec"})
    assert system["quotes"] == {"province": "in Quebec"}
