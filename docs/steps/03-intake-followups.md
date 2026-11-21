# Step 3: Intake and follow-up questions

**Status:** Done. Tested by Kawtar with a real model on Nov 21, 2026 · **Model:** Fable, medium

## Goal
Let someone describe an AI tool in plain words, turn the description into facts, and ask only the questions that are still needed.

## Why it matters
Before this step, you could only pick one of three demo tools and edit facts by hand. Now anyone can describe their own tool. This is the step that makes the app interactive.

Think of the nurse at the start of a check-up: she listens to what you say, writes down what she understood, checks it with you, and only then asks about what you did not mention.

## Tasks
- [x] Decide yes, no or "don't know yet" for every rule condition (`app/conditions.py`)
- [x] Choose the questions to ask, in two rounds (`app/followup.py`)
- [x] The AI reading step through OpenRouter, with a demo mode that needs no key (`app/model.py`)
- [x] Never trust the model's answer as is: keep only real facts with valid values
- [x] "New check-up" screen: describe, confirm, answer, summary (`app/intake_screen.py`)
- [x] Every fact tagged with where it came from: description, guessed, or answer
- [x] Save the new system to the registry and write the intake in the audit log
- [x] `.env.example` and a privacy notice on the description box
- [x] Tests: 28 new ones, 66 in total
- [x] Kawtar tries the examples in demo mode
- [x] Kawtar adds an OpenRouter key and tries her own description (LoanQuick: facts, questions and summary all correct)

## How it works: four fixed stages

```mermaid
flowchart LR
    A[1 Describe<br/>type a paragraph] --> B[2 Confirm<br/>check what the app understood]
    B --> C[3 Answer<br/>round 1, then round 2]
    C --> D[4 Summary<br/>saved and logged]
    M{{AI model}} -.-> B
    Q[(rules and questions)] -.-> C
```

The AI model is used once, between stages 1 and 2. Everything else is ordinary code. This is a fixed workflow, not an agent: the model never chooses what happens next.

## The two rounds of questions

| Round | Question behind it | Example for HireFast |
|---|---|---|
| 1 | Is this rule about you? | How many employees? Are jobs advertised to the public? |
| 2 | Did you do what it asks? | Do your postings say AI is used? (asked only if the rule applies) |

A rule that is already ruled out never produces a question. A store chatbot is never asked about job postings. A question you skip is not asked again.

## How each file works

### `app/conditions.py`: three answers, not two
Every condition can be true, false, or unknown. "Unknown" is what triggers a question.

```python
check_one("ON", "ON")     # True
check_one("QC", "ON")     # False
check_one(None, "ON")     # None: we don't know yet
```

One false condition rules a rule out, even if other facts are unknown. Example: a Quebec business is never asked how many employees it has for the Ontario rule.

### `app/followup.py`: what to ask
- `questions_to_ask(system)` goes through the 17 rules and collects the unknown facts, with the reason each rule gives.
- `current_round(system, skip)` returns round 1, or round 2 once round 1 is finished.
- `rules_that_apply(system)` sorts the rules into applies, does not apply, and can't tell yet.

### `app/model.py`: the AI reading step
- `build_prompt()` gives the model the list of 32 facts, the allowed answers, and three instructions: only include what the text supports, say whether each fact is from the description or guessed, never decide whether a law is respected.
- `clean_facts()` checks the model's answer. A wrong kind of value, an answer outside the allowed list, or a fact that does not exist is dropped and shown to the user as ignored.
- **Demo mode:** with no key, the three example descriptions (EN and FR) use saved answers from `data/demo_extractions.json`.
- **With a key:** the description goes to a model through OpenRouter. The key lives in `.env`, which is never uploaded.

### `app/intake_screen.py`: the screen
Streamlit re-runs the page on every click, so the current stage and the draft answers are kept in `st.session_state`.

## Where each fact comes from
| Tag | Meaning |
|---|---|
| from your description | the model found it in the text, and shows the words it used |
| guessed, please check | the model inferred it |
| from your answer | you answered a question, or corrected a fact |

## Responsible AI choices in this step
- **The model reads, the rules decide.** The prompt forbids judging whether a law is respected.
- **The model is not trusted blindly.** Its answer is validated, and the user confirms every fact.
- **Guesses are labelled.** The reviewer knows what to double-check.
- **Privacy notice.** The screen says not to include personal or confidential information, and that the text is sent to a model.
- **Unknown stays unknown.** A skipped question is not turned into a "no".

## A bug this step found in step 2
The Ontario rule had `province: ON` without quotes. In YAML, an unquoted ON means "true", so the rule was waiting for a province equal to true and could never apply. Nothing checked rules against facts until this step, so the tests had not caught it. Fixed with quotes, and the loader now refuses any condition whose value is the wrong kind.

## What was tested, and what was not
- Tested: the three examples in EN and FR through the full screen flow, question selection, validation of model answers, error messages.
- The live call to OpenRouter could not be tested while building (no key in the build environment). Kawtar tested it on Nov 21, 2026 with a new description, LoanQuick. The model found the right facts, labelled its guesses, and did not invent a number of employees.

## Easy to confuse
- **Round 1 vs round 2:** round 1 decides whether a rule is about you. Round 2 asks whether you met it.
- **Guessed vs unknown:** guessed means the model filled something in and you should check it. Unknown means nothing was filled in.
- **Demo mode vs model mode:** demo mode uses saved answers for three texts. Model mode reads any text.
- **Workflow vs agent:** here the steps are fixed and the model does one job. An agent would choose its own next step.

## What you learn
- How to ask a model for structured data and check what comes back.
- Why "unknown" needs to be a real value.
- How to keep an API key out of a repository.

## How to try it on your laptop
Demo mode (no key needed):
```
git pull
del data\registry.json
pip install -r requirements.txt
pytest
streamlit run app/main.py
```
Open "New check-up", click HireFast, then "Read my description".

With a key:
1. Copy `.env.example` to `.env`.
2. Paste your OpenRouter key after `OPENROUTER_API_KEY=`.
3. Restart the app and type your own description.

## Done when
The three examples work in both languages, a typed description works with a key, and the new system appears in the registry and the audit log.
