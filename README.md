# Responsible AI Check-up

A check-up for your AI project. Describe your AI tool in plain words, answer a few follow-up questions, and get a report card on which Canadian rules apply, whether you meet them, and what to fix.

Built for the AI Ladies Lounge Build Lab 2026.

> Status: steps 0 to 7 of 8 built (foundation, rule packs, intake and follow-up questions, checker, report card, human review, PDF export). Putting it online comes next. Not legal advice.

## Project structure

- `app/` the Streamlit app (screens and logic)
- `rules/` rule packs in YAML, one file per pack
- `data/` demo AI systems and the audit log
- `tests/` automatic tests
- `docs/` learning guide: architecture, roadmap, step-by-step tasks, decisions, glossary

New here? Start with [docs/README.md](docs/README.md).

## Run locally

```
pip install -r requirements.txt
streamlit run app/main.py
```

The app runs in demo mode without any key. To read your own descriptions, copy `.env.example` to `.env` and add an OpenRouter key.
