# Step 1: Foundation

**Status:** Built, waiting for review · **Model:** Opus, medium

## Goal
Build the data the app runs on: the registry, the three demo systems, the audit log and EN/FR text.

## Why it matters
The checker and screens all read from these. If the data shape is clear, every later step is easier.

Think of a school nurse's office before any check-up: you need patient files, a few practice patients, a notebook for what happened, and signs in two languages.

## Visual explainer
Open [`docs/visual/step-01-foundation.html`](../visual/step-01-foundation.html) in your browser (on your laptop, double-click the file). It shows the six parts, the 10 facts, how the parts connect, and what happens when you change a fact.

## Tasks
- [x] Define what a "system" record looks like (the fields the rules need)
- [x] Write the three demo systems: HireFast, AskMaple, BenefitCheck
- [x] Build `registry.py` to load systems and change facts
- [x] Build `audit.py`: add-only log, one line per action
- [x] Add `app/locales/en.json` and `fr.json` and a language switch
- [x] Starter screen: see a system's facts, change a fact, see the audit log
- [x] Tests: demo systems load, log never edits old lines, every EN label has an FR label (16 tests)
- [x] Kawtar runs the app and the tests on her laptop (16 passed)

## How each file works

### `data/demo_systems.json`: the practice patients
- Three made-up AI systems, each with a short description in EN and FR and 10 facts.
- Unknown facts are written as `null`. Example: we don't know how many employees HireFast's company has.

```json
"employee_count": null,
"decides_about_people": true,
```

**What this shows:** `null` (unknown) and `false` (no) are different. Unknown facts are what the app will ask about in step 3.

### `app/registry.py`: the box of file cards
- `FIELDS` lists the 10 facts a card can hold and what kind of value each takes (yes/no, number, text).
- `load_registry()` reads the cards. On first run it copies the demo systems into `data/registry.json`.
- `update_fact()` changes one fact and refuses wrong values, for example the word "lots" as an employee count.
- `unknown_facts()` lists what we don't know yet. HireFast has 3 unknown facts.

### `app/audit.py`: the diary written in pen
- `log_action()` adds one line at the end of `data/audit_log.jsonl`: who, what, when.
- `read_log()` reads all lines.
- There is on purpose no function to edit or delete. A test checks this.

```json
{"when": "2026-11-12T20:15:00+00:00", "who": "Kawtar", "action": "update_fact",
 "system": "hirefast", "details": {"field": "employee_count", "old": null, "new": 300}}
```

### `app/i18n.py` and `app/locales/`: the bilingual signs
- Every label on screen is looked up by a key: `t("title", "fr")` gives "Bilan d'IA responsable".
- The words live in `en.json` and `fr.json`, not in the code, so a translator can fix French without touching Python.

### `app/main.py`: the screen
- Language switch in the sidebar.
- **AI systems** tab: pick a system, see its facts (unknown shows as "? unknown"), change a fact.
- **Audit log** tab: every change, newest first.
- Changing a fact does two things at once: saves it to the registry and writes a line in the audit log.

### `tests/`: the quizzes
| File | What it checks |
|---|---|
| `test_registry.py` | 3 demo systems load, all facts valid, unknown stays unknown, wrong values refused |
| `test_audit.py` | lines added in order, old lines never change, no edit or delete function exists |
| `test_i18n.py` | every EN label has an FR label, every fact has a label |

## Easy to confuse
- **`demo_systems.json` vs `registry.json`**: the first is the clean starting copy (saved in GitHub). The second is the working copy that changes when you edit facts (not saved in GitHub, see `.gitignore`).
- **Registry vs audit log**: the registry says what a system is now. The audit log says who changed what, and when.

## What you learn
- **Data model**: deciding the fields before writing logic.
- **Unknown vs false**: the difference that makes follow-up questions possible.
- **Append-only log**: why audit records are never edited.

## How to try it on your laptop
```
cd C:\dev\responsible-ai-checkup
git pull
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest
streamlit run app/main.py
```
Then: switch to FR, pick HireFast, change "Number of employees" to 300 with your name, and open the Audit log tab.

## Done when
The app shows the three demo systems in EN and FR, a fact change appears in the audit log, and all tests pass.
