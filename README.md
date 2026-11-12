# Responsible AI Check-up

A check-up for your AI project. Describe your AI tool in plain words, answer a few follow-up questions, and get a report card on which Canadian rules apply, whether you meet them, and what to fix.

Built for the AI Ladies Lounge Build Lab 2026.

> Status: early setup. Not legal advice.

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
