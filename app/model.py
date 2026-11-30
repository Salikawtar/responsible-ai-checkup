"""The AI reading step: turn a plain-words description into facts.

This is the only place the app talks to an AI model. The model does ONE job:
read a description and fill in the facts it can find. It never decides whether
a rule is met. The rules do that (step 4).

Two ways to run:
    With a key   The description is sent to a model through OpenRouter.
    Demo mode    No key needed. The three demo descriptions use saved answers.

The model's answer is never trusted as is. `clean_facts` keeps only real facts
with the right kind of value and throws the rest away.
"""

import json
import os
from pathlib import Path

import requests

from app import registry, rules

ROOT = Path(__file__).resolve().parent.parent
DEMO_FILE = ROOT / "data" / "demo_extractions.json"
ENV_FILE = ROOT / ".env"

API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "anthropic/claude-haiku-5.5"

# Where a fact came from. Shown next to each fact so the reviewer knows what to double-check.
SOURCES = ["description", "guessed"]


class ModelError(Exception):
    """Something went wrong while asking the model.

    It carries a short code (for example "no_credit"). The screen turns the code
    into a sentence in the user's language (labels "err_..." in app/locales).
    """

    def __init__(self, code, detail=""):
        super().__init__(code)
        self.code, self.detail = code, detail


def read_secret(name):
    """Look for a setting in Streamlit secrets (the Secrets box on Streamlit Cloud).

    Returns None when there are no secrets at all, which is normal on a laptop.
    """
    try:
        import streamlit as st
        value = st.secrets.get(name)
    except Exception:  # no secrets file, or not running inside Streamlit
        return None
    return str(value) if value else None


def read_setting(name):
    """Look for a setting in three places, in this order:

    1. the environment
    2. Streamlit secrets (used online, on Streamlit Cloud)
    3. the .env file (used on a laptop)
    """
    if os.environ.get(name):
        return os.environ[name]
    secret = read_secret(name)
    if secret:
        return secret
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            key, _, value = line.partition("=")
            if key.strip() == name and value.strip():
                return value.strip().strip('"').strip("'")
    return None


def has_key():
    return bool(read_setting("OPENROUTER_API_KEY"))


def load_demo():
    return json.loads(DEMO_FILE.read_text(encoding="utf-8"))


def demo_match(description):
    """In demo mode, find the saved answer for one of the demo descriptions."""
    wanted = " ".join(description.split()).lower()
    for example in load_demo():
        for text in example["description"].values():
            if " ".join(text.split()).lower() == wanted:
                return example
    return None


def build_prompt():
    """The instructions for the model: the list of facts, their allowed answers, and the rules of the game."""
    wording = rules.load_questions()
    lines = []
    for fact, kind in registry.FIELDS.items():
        if fact in registry.CHOICES:
            allowed = "one of: " + ", ".join(registry.CHOICES[fact])
        else:
            allowed = {bool: "true or false", int: "a whole number", str: "a short text"}[kind]
        if fact == "province":
            allowed = "a two-letter Canadian province or territory code such as ON, QC, BC"
        if fact == "sector":
            allowed = "one lowercase word such as employment, retail, health, finance, public_services"
        lines.append(f'- "{fact}" ({allowed}): {wording[fact]["en"]}')
    return (
        "You read a short description of an AI tool and fill in facts about it.\n"
        "The description may be in English or French.\n\n"
        "Facts you may fill in:\n" + "\n".join(lines) + "\n\n"
        "Rules:\n"
        "1. Only include a fact if the description supports it. Leave out anything it does not mention.\n"
        '2. For each fact give "value" and "source".\n'
        '   source is "description" when the text says it clearly, with a short "quote" from the text.\n'
        '   source is "guessed" when you infer it and the text does not say it directly.\n'
        "3. Never invent numbers. Never decide whether a law is respected.\n"
        '4. Also give "name": a short name for the tool, taken from the description if it has one.\n\n'
        'Answer with JSON only, in this shape:\n'
        '{"name": "...", "facts": {"sector": {"value": "retail", "source": "description", "quote": "..."}}}'
    )


def clean_facts(raw):
    """Keep only real facts with valid values. Anything else from the model is dropped.

    Returns {"name": str or None, "facts": {fact: {"value", "source", "quote"}}, "dropped": [facts]}.
    """
    facts, dropped = {}, []
    for fact, item in (raw.get("facts") or {}).items():
        if not isinstance(item, dict) or item.get("value") is None:
            continue
        value = item["value"]
        if fact == "province" and isinstance(value, str):
            value = value.strip().upper()
        try:
            registry.check_value(fact, value)
        except ValueError:
            dropped.append(fact)
            continue
        source = item.get("source") if item.get("source") in SOURCES else "guessed"
        facts[fact] = {"value": value, "source": source, "quote": str(item.get("quote") or "")[:200]}
    name = raw.get("name")
    return {"name": name.strip()[:60] if isinstance(name, str) and name.strip() else None, "facts": facts, "dropped": dropped}


def parse_json(text):
    """Models sometimes wrap JSON in ``` marks or add a sentence. Pull out the JSON part."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ModelError("bad_format")
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        raise ModelError("bad_format")


def ask_model(description, post=requests.post):
    """Send the description to the model through OpenRouter and return its raw answer."""
    key = read_setting("OPENROUTER_API_KEY")
    try:
        response = post(
            API_URL,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={
                "model": read_setting("CHECKUP_MODEL") or DEFAULT_MODEL,
                "temperature": 0,
                "messages": [
                    {"role": "system", "content": build_prompt()},
                    {"role": "user", "content": description},
                ],
            },
            timeout=60,
        )
    except requests.RequestException:
        raise ModelError("unreachable")
    if response.status_code == 401:
        raise ModelError("key_refused")
    if response.status_code == 402:
        raise ModelError("no_credit")
    if response.status_code != 200:
        raise ModelError("model_error", str(response.status_code))
    try:
        return response.json()["choices"][0]["message"]["content"]
    except (KeyError, IndexError, ValueError):
        raise ModelError("bad_format")


def extract_facts(description, post=requests.post):
    """Turn a description into facts.

    Returns clean_facts(...) plus "mode": "demo" or "model".
    Raises ModelError with a code the screen can translate.
    """
    description = (description or "").strip()
    if len(description) < 20:
        raise ModelError("too_short")

    example = demo_match(description)
    if example:
        return {**clean_facts(example), "mode": "demo"}

    if not has_key():
        raise ModelError("demo_only")
    return {**clean_facts(parse_json(ask_model(description, post))), "mode": "model"}
