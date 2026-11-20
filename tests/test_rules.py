from app import i18n, registry, rules


def test_three_packs_load():
    names = [pack["pack"] for pack in rules.load_packs()]
    assert names == ["federal-government", "ontario-hiring", "privacy"]


def test_every_pack_has_a_name_and_date():
    for pack in rules.load_packs():
        assert pack["name"]["en"] and pack["name"]["fr"]
        assert pack["summary"]["en"] and pack["summary"]["fr"]
        assert pack["checked_on"]


def test_every_rule_is_well_formed():
    for rule in rules.all_rules():
        assert rules.rule_problems(rule) == [], rule["id"]


def test_rule_ids_are_unique():
    ids = [rule["id"] for rule in rules.all_rules()]
    assert len(ids) == len(set(ids))


def test_every_fact_used_by_a_rule_has_a_question_in_both_languages():
    questions = rules.load_questions()
    for rule in rules.all_rules():
        for fact in rules.facts_used(rule):
            assert questions[fact]["en"] and questions[fact]["fr"], fact


def test_every_question_is_about_a_real_fact():
    for fact in rules.load_questions():
        assert fact in registry.FIELDS, fact


def test_proposed_and_good_practice_rules_can_never_fail():
    for rule in rules.all_rules():
        if rule["binding"] in ("proposed", "good_practice"):
            assert rule["binding"] not in rules.CAN_FAIL


def test_every_binding_label_is_translated():
    for binding in rules.BINDINGS:
        assert i18n.t(f"binding_{binding}", "fr") != f"binding_{binding}"


def test_a_broken_rule_is_caught():
    good = rules.all_rules()[0]
    assert rules.rule_problems({**good, "binding": "maybe"})
    assert rules.rule_problems({**good, "applies_if": {"made_up_fact": True}})
    assert rules.rule_problems({**good, "follow_up": []})
    assert rules.rule_problems({k: v for k, v in good.items() if k != "fix"})


def test_condition_formats():
    assert rules.condition_problems({"employee_count": ">= 25"}) == []
    assert rules.condition_problems({"province": {"not_in": ["QC", "BC"]}}) == []
    assert rules.condition_problems({"whose_info": {"in": ["customers", "public"]}}) == []
    assert rules.condition_problems({"whose_info": "aliens"})
    assert rules.condition_problems({"employee_count": ">= many"})


def test_review_questions_and_coming_next_are_bilingual():
    for question in rules.load_review_questions()["questions"]:
        assert question["en"] and question["fr"]
        assert rules.condition_problems(question["applies_if"]) == []
    for item in rules.load_coming_next():
        assert item["name"]["en"] and item["name"]["fr"]
        assert rules.condition_problems(item["relevant_if"]) == []


def rule(rule_id):
    return next(r for r in rules.all_rules() if r["id"] == rule_id)


def test_there_are_17_rules():
    assert len(rules.all_rules()) == 17


def test_federal_notice_applies_at_every_impact_level():
    # Found in Kawtar's review (Nov 20, 2026): Appendix C requires notice from level I.
    assert "impact_level" not in rule("DADM-NOTICE")["applies_if"]


def test_peer_review_and_human_decision_still_depend_on_the_level():
    assert rule("DADM-PEER-REVIEW")["applies_if"]["impact_level"] == ">= 2"
    assert rule("DADM-HUMAN-DECISION")["applies_if"]["impact_level"] == ">= 3"


def test_bill_c36_only_covers_significant_decisions_and_can_never_fail():
    c36 = rule("C36-ADM-EXPLANATION")
    assert c36["applies_if"]["affects_rights_or_money"] is True
    assert c36["binding"] == "proposed"


def test_quebec_has_three_rules_from_section_12_1():
    quebec = [r for r in rules.all_rules() if r["id"].startswith("QC-12.1")]
    assert len(quebec) == 3
    assert all("12.1" in r["source"]["citation"] for r in quebec)
