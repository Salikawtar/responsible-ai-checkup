"""English and French text.

Every label on screen is looked up by a key, for example t("title", "fr").
The words live in app/locales/en.json and fr.json, not in the code.
"""

import json
from pathlib import Path

FOLDER = Path(__file__).resolve().parent / "locales"
LANGUAGES = ["en", "fr"]


def load(lang):
    return json.loads((FOLDER / f"{lang}.json").read_text(encoding="utf-8"))


_TEXT = {lang: load(lang) for lang in LANGUAGES}


def t(key, lang="en"):
    """Return the label for a key. If it is missing, show the key so we notice."""
    return _TEXT.get(lang, {}).get(key, key)
