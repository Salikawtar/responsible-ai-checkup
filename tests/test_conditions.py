from app import conditions, registry, rules


def blank(**facts):
    """A system card where every fact is unknown, except the ones given."""
    return {**{f: None for f in registry.FIELDS}, **facts}


def rule(rule_id):
    return next(r for r in rules.all_rules() if r["id"] == rule_id)


def test_a_condition_has_three_answers():
    assert conditions.check_one("ON", "ON") is True
    assert conditions.check_one("QC", "ON") is False
    assert conditions.check_one(None, "ON") is None          # unknown is not "no"


def test_the_four_ways_to_write_a_condition():
    assert conditions.check_one(300, ">= 25") is True
    assert conditions.check_one(12, ">= 25") is False
    assert conditions.check_one("customers", {"in": ["customers", "public"]}) is True
    assert conditions.check_one("QC", {"not_in": ["QC", "BC", "AB"]}) is False


def test_one_false_condition_rules_a_rule_out_even_with_unknowns():
    quebec_business = blank(province="QC")
    assert conditions.rule_applies(quebec_business, rule("ON-ESA-AI-DISCLOSURE")) is False


def test_ontario_rule_needs_all_four_conditions():
    system = blank(province="ON", sector="employment")
    assert conditions.rule_applies(system, rule("ON-ESA-AI-DISCLOSURE")) is None
    system.update(advertises_jobs_publicly=True, employee_count=300)
    assert conditions.rule_applies(system, rule("ON-ESA-AI-DISCLOSURE")) is True
    system["employee_count"] = 12
    assert conditions.rule_applies(system, rule("ON-ESA-AI-DISCLOSURE")) is False


def test_pipeda_applies_to_customers_but_not_to_ontario_job_applicants():
    shop = blank(org_type="private_business", uses_personal_info=True, province="ON",
                 whose_info="customers", federally_regulated=False)
    assert conditions.rule_applies(shop, rule("PIPEDA-CONSENT")) is True
    shop["whose_info"] = "job_applicants"
    assert conditions.rule_applies(shop, rule("PIPEDA-CONSENT")) is False


def test_rules_tied_to_the_impact_level_wait_for_it():
    federal = blank(org_type="federal_government", decides_about_people=True)
    assert conditions.rule_applies(federal, rule("DADM-NOTICE")) is True          # every level
    assert conditions.rule_applies(federal, rule("DADM-PEER-REVIEW")) is None     # level unknown
    assert "reversibility" in conditions.unknown_facts_in(federal, rule("DADM-PEER-REVIEW")["applies_if"])


def test_unquoted_ON_in_yaml_is_caught():
    # YAML reads an unquoted ON as true. The loader must refuse it.
    assert rules.condition_problems({"province": True})
    assert rules.condition_problems({"province": "ON"}) == []
    assert rule("ON-ESA-AI-DISCLOSURE")["applies_if"]["province"] == "ON"
