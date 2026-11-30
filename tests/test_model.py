import pytest

from app import i18n, model, registry


class FakeResponse:
    def __init__(self, status_code=200, content="{}"):
        self.status_code, self._content = status_code, content

    def json(self):
        return {"choices": [{"message": {"content": self._content}}]}


def fake_post(response):
    def post(url, headers, json, timeout):
        post.sent = json
        return response
    return post


@pytest.fixture
def with_key(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")


@pytest.fixture
def no_key(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setattr(model, "ENV_FILE", model.ROOT / "no-such-file")
    monkeypatch.setattr(model, "read_secret", lambda name: None)


def test_demo_descriptions_work_without_a_key(no_key):
    for example in model.load_demo():
        for lang in ("en", "fr"):
            result = model.extract_facts(example["description"][lang])
            assert result["mode"] == "demo" and result["dropped"] == []
            assert result["name"] == example["name"]


def test_demo_facts_are_all_valid(no_key):
    for example in model.load_demo():
        for fact, item in example["facts"].items():
            registry.check_value(fact, item["value"])
            assert item["source"] in model.SOURCES


def test_other_descriptions_need_a_key(no_key):
    with pytest.raises(model.ModelError) as error:
        model.extract_facts("A tool that sorts support tickets for a small company in Manitoba.")
    assert error.value.code == "demo_only"


def test_too_short_description_is_refused(no_key):
    with pytest.raises(model.ModelError) as error:
        model.extract_facts("a chatbot")
    assert error.value.code == "too_short"


def test_the_prompt_lists_every_fact():
    prompt = model.build_prompt()
    for fact in registry.FIELDS:
        assert f'"{fact}"' in prompt
    assert "Never decide whether a law is respected" in prompt


def test_a_good_model_answer_is_kept(with_key):
    answer = '{"name": "TicketSort", "facts": {"province": {"value": "mb", "source": "description", "quote": "in Manitoba"}, "employee_count": {"value": 40, "source": "guessed"}}}'
    post = fake_post(FakeResponse(content="```json\n" + answer + "\n```"))
    result = model.extract_facts("A tool that sorts support tickets for a company in Manitoba.", post=post)
    assert result["mode"] == "model" and result["name"] == "TicketSort"
    assert result["facts"]["province"] == {"value": "MB", "source": "description", "quote": "in Manitoba"}
    assert result["facts"]["employee_count"]["source"] == "guessed"
    assert post.sent["messages"][1]["content"].startswith("A tool that sorts")


def test_bad_values_from_the_model_are_dropped_not_trusted():
    raw = {"facts": {
        "employee_count": {"value": "lots", "source": "description"},      # wrong kind
        "reversibility": {"value": "sort of", "source": "guessed"},        # not an allowed answer
        "made_up_fact": {"value": True, "source": "description"},          # not a real fact
        "is_generative": {"value": True, "source": "the model said so"},   # odd source
        "sector": {"value": None},                                         # empty
    }}
    result = model.clean_facts(raw)
    assert set(result["facts"]) == {"is_generative"}
    assert result["facts"]["is_generative"]["source"] == "guessed"
    assert set(result["dropped"]) == {"employee_count", "reversibility", "made_up_fact"}


@pytest.mark.parametrize("status, code", [(401, "key_refused"), (402, "no_credit"), (500, "model_error")])
def test_api_errors_become_clear_codes(with_key, status, code):
    with pytest.raises(model.ModelError) as error:
        model.extract_facts("A tool that sorts support tickets for a company.", post=fake_post(FakeResponse(status)))
    assert error.value.code == code


def test_an_answer_that_is_not_json_is_refused(with_key):
    with pytest.raises(model.ModelError) as error:
        model.extract_facts("A tool that sorts support tickets for a company.",
                            post=fake_post(FakeResponse(content="Sorry, I cannot help with that.")))
    assert error.value.code == "bad_format"


def test_every_error_code_has_a_message_in_both_languages():
    for code in ("too_short", "demo_only", "bad_format", "unreachable", "key_refused", "no_credit", "model_error"):
        for lang in ("en", "fr"):
            assert i18n.t(f"err_{code}", lang) != f"err_{code}"


def test_a_new_system_is_added_with_its_sources(tmp_path):
    systems = registry.load_demo_systems()
    system = registry.add_system(systems, "HireFast", "Ranks applicants.", {"province": "ON"}, {"province": "description"})
    assert system["id"] == "hirefast-2"                    # the id never clashes with an existing one
    assert system["province"] == "ON" and system["employee_count"] is None
    assert system["sources"] == {"province": "description"}
    with pytest.raises(ValueError):
        registry.add_system(systems, "Bad", "x", {"employee_count": "lots"}, {})


def test_key_is_read_from_streamlit_secrets(no_key, monkeypatch):
    """Online, the key lives in Streamlit secrets, not in a .env file."""
    monkeypatch.setattr(model, "read_secret", lambda name: "secret-key" if name == "OPENROUTER_API_KEY" else None)
    assert model.read_setting("OPENROUTER_API_KEY") == "secret-key"
    assert model.has_key()


def test_environment_wins_over_secrets(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "env-key")
    monkeypatch.setattr(model, "read_secret", lambda name: "secret-key")
    assert model.read_setting("OPENROUTER_API_KEY") == "env-key"


def test_no_secrets_file_is_not_an_error():
    """On a laptop there is no secrets file. That must quietly give None."""
    assert model.read_secret("SOMETHING_THAT_DOES_NOT_EXIST") is None
