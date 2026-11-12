from app import impact, registry, rules


def demo(system_id):
    return registry.get_system(registry.load_demo_systems(), system_id)


def test_impact_factors_are_real_facts_with_valid_answers():
    for factor in rules.load_impact_config()["factors"]:
        fact = factor["fact"]
        assert fact in registry.FIELDS
        if fact in registry.CHOICES:
            assert set(factor["points"]) == set(registry.CHOICES[fact])


def test_missing_answer_means_no_estimate():
    result = impact.estimate(demo("hirefast"))
    assert result["level"] is None
    assert result["missing"] == ["fully_automated"]


def test_store_chatbot_is_low():
    result = impact.estimate(demo("askmaple"))
    assert (result["level"], result["label"]) == (1, "low")


def test_federal_benefits_tool_is_level_3():
    result = impact.estimate(demo("benefitcheck"))
    assert (result["level"], result["label"]) == (3, "3")


def test_highest_answers_give_level_4():
    worst = {"org_type": "federal_government", "affects_rights_or_money": True, "reversibility": "irreversible",
             "data_sensitivity": "sensitive", "fully_automated": True, "serves_vulnerable_people": True}
    assert impact.estimate(worst)["level"] == 4
