from app import followup, model, registry


def from_demo(example_id, **extra):
    """Build a system card from a saved demo extraction, like the intake screen does."""
    example = next(e for e in model.load_demo() if e["id"] == example_id)
    facts = {f: item["value"] for f, item in example["facts"].items()}
    return {**{f: None for f in registry.FIELDS}, **facts, **extra}


def facts_asked(system, skip=()):
    return [q["fact"] for q in followup.current_round(system, skip)]


def test_hirefast_round_1_asks_what_decides_the_ontario_rule():
    asked = facts_asked(from_demo("hirefast"))
    assert "employee_count" in asked and "advertises_jobs_publicly" in asked
    assert "posting_discloses_ai" not in asked          # round 2: only once the rule applies


def test_hirefast_round_2_asks_about_the_posting_once_the_rule_applies():
    system = from_demo("hirefast", employee_count=300, advertises_jobs_publicly=True,
                       fully_automated=False, reversibility="possible", serves_vulnerable_people=False)
    assert "posting_discloses_ai" in facts_asked(system)


def test_a_small_employer_is_never_asked_about_its_postings():
    system = from_demo("hirefast", employee_count=12, advertises_jobs_publicly=True,
                       fully_automated=False, reversibility="possible", serves_vulnerable_people=False)
    assert "posting_discloses_ai" not in facts_asked(system)


def test_a_store_chatbot_is_not_asked_hiring_or_federal_questions():
    asked = [q["fact"] for q in followup.questions_to_ask(from_demo("askmaple"))]
    for fact in ("posting_discloses_ai", "aia_completed", "peer_reviewed", "employee_count"):
        assert fact not in asked


def test_a_skipped_question_is_not_asked_twice_and_does_not_block_round_2():
    system = from_demo("hirefast", employee_count=300, advertises_jobs_publicly=True)
    skipped = ["fully_automated", "reversibility", "serves_vulnerable_people"]
    assert facts_asked(system, skip=skipped) == ["posting_discloses_ai", "explains_decisions_on_request"] or \
        "posting_discloses_ai" in facts_asked(system, skip=skipped)
    assert not set(skipped) & set(facts_asked(system, skip=skipped))


def test_every_question_has_wording_in_both_languages():
    for example in ("hirefast", "askmaple", "benefitcheck"):
        for q in followup.questions_to_ask(from_demo(example)):
            assert q["question"]["en"] and q["question"]["fr"]
            if q["why"]:                                   # a reason is shown when a rule gives one
                assert q["why"]["en"] and q["why"]["fr"]


def test_the_key_hirefast_questions_come_with_a_reason():
    reasons = {q["fact"]: q["why"] for q in followup.questions_to_ask(from_demo("hirefast"))}
    assert "25 employees" in reasons["employee_count"]["en"]
    assert reasons["advertises_jobs_publicly"]["fr"]


def test_rules_are_sorted_into_three_groups():
    placed = followup.rules_that_apply(from_demo("benefitcheck"))
    ids = {key: [r["id"] for r in group] for key, group in placed.items()}
    assert "DADM-AIA" in ids["applies"]
    assert "ON-ESA-AI-DISCLOSURE" in ids["not_applicable"]
    assert "DADM-PEER-REVIEW" in ids["unknown"]           # waits for the impact level
    assert sum(len(g) for g in placed.values()) == 17
