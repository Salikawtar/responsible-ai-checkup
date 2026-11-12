from app import i18n, registry


def test_every_english_label_has_a_french_label():
    en, fr = i18n.load("en"), i18n.load("fr")
    assert set(en) == set(fr)
    assert all(fr[k].strip() for k in fr)


def test_every_fact_has_a_label():
    for field in registry.FIELDS:
        assert f"field_{field}" in i18n.load("en")


def test_switching_language_changes_the_text():
    assert i18n.t("title", "en") != i18n.t("title", "fr")


def test_missing_key_shows_the_key():
    assert i18n.t("not_a_real_key", "fr") == "not_a_real_key"
