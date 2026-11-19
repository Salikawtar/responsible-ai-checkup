import pytest

from app import registry


def test_three_demo_systems_load():
    ids = [s["id"] for s in registry.load_demo_systems()]
    assert ids == ["hirefast", "askmaple", "benefitcheck"]


def test_demo_systems_only_use_known_fields():
    for s in registry.load_demo_systems():
        for field in registry.FIELDS:
            assert field in s, f"{s['id']} is missing {field}"
            registry.check_value(field, s[field])


def test_demo_systems_have_both_languages():
    for s in registry.load_demo_systems():
        assert s["description"]["en"] and s["description"]["fr"]


def test_unknown_is_not_the_same_as_no():
    hirefast = registry.get_system(registry.load_demo_systems(), "hirefast")
    # We don't know HireFast's employee count yet: this must stay unknown, not "no".
    assert hirefast["employee_count"] is None
    assert "employee_count" in registry.unknown_facts(hirefast)


def test_registry_starts_from_demo_systems(tmp_path):
    path = tmp_path / "registry.json"
    systems = registry.load_registry(path)
    assert len(systems) == 3
    assert path.exists()


def test_update_fact_saves_and_returns_old_value(tmp_path):
    path = tmp_path / "registry.json"
    systems = registry.load_registry(path)
    old = registry.update_fact(systems, "hirefast", "employee_count", 300)
    registry.save_registry(systems, path)
    assert old is None
    reloaded = registry.load_registry(path)
    assert registry.get_system(reloaded, "hirefast")["employee_count"] == 300


def test_wrong_kind_of_value_is_refused():
    systems = registry.load_demo_systems()
    with pytest.raises(ValueError):
        registry.update_fact(systems, "hirefast", "employee_count", "lots")
    with pytest.raises(ValueError):
        registry.update_fact(systems, "hirefast", "employee_count", True)
    with pytest.raises(ValueError):
        registry.update_fact(systems, "hirefast", "made_up_field", 1)


def test_text_facts_with_fixed_answers_refuse_other_words():
    systems = registry.load_demo_systems()
    registry.update_fact(systems, "hirefast", "reversibility", "hard")
    with pytest.raises(ValueError):
        registry.update_fact(systems, "hirefast", "reversibility", "sort of")
