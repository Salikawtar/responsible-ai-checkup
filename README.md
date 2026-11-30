# Responsible AI Check-up

A check-up for your AI project. Describe your AI tool in plain words, answer a few follow-up questions, and get a report card on which Canadian rules apply, whether you meet them, and what to fix. English and French.

Built for the AI Ladies Lounge Build Lab 2026. **Not legal advice.**

**Try it online:** [responsible-ai-checkup.streamlit.app](https://responsible-ai-checkup.streamlit.app/)

The four examples work right away. If the app was asleep, it takes about a minute to wake up.

**Watch the 3-minute demo:**

[![Watch the demo on YouTube](https://img.youtube.com/vi/urkn6mAt-IY/hqdefault.jpg)](https://youtu.be/urkn6mAt-IY)

(Script: [docs/visual/demo-video-script.md](docs/visual/demo-video-script.md))

## The problem

Canada has no single AI law. The rules that apply to an AI tool are spread across privacy law, provincial laws and federal policies, and some are still bills. A small business or a public servant building an AI tool rarely knows which ones matter to them.

An example: since January 1, 2026, Ontario employers with 25 or more employees must say in a job posting if AI is used to screen, assess or select applicants. Many teams using AI hiring tools have never heard of it.

## What the app does

1. **Describe** your AI tool in a few sentences, the way you would explain it to a colleague.
2. **Answer** a few follow-up questions. The app asks only what changes a result, in two short rounds.
3. **Get a report card**: rule by rule, met, not met, coming (for bills), or suggested (for good practice), with the evidence, the official source and what to fix.
4. **Review and sign**: a person accepts, changes or sets aside each finding, then signs off.
5. **Download a PDF** in English or French.

## The demo story

| Example | What it is | What it shows |
|---|---|---|
| HireFast | An AI that ranks job applicants in Ontario | The Ontario job posting rule. PIPEDA does not cover the job applicants |
| LoanQuick | A Quebec credit union tool that approves or refuses loans automatically | The same "no" is "not met" under Quebec law and only "coming" under Bill C-36 |
| AskMaple | A store chatbot | Mostly fine: not every AI tool is a problem |
| BenefitCheck | A federal benefit pre-screening tool | Federal Directive on Automated Decision-Making, impact level 3 |

The sidebar has a switch, "What if Bill C-36 becomes law". Turn it on and LoanQuick's "coming" becomes "not met", and the app warns that a rule changed since the last review.

The examples work without any AI key (demo mode with saved answers).

## How it works

```
Plain words  ->  AI model reads them  ->  facts  ->  rules decide  ->  report card  ->  a person signs
```

- **The AI model has one job: reading the description.** It turns sentences into facts and marks each one as "from the description" or "guessed". It never decides whether a rule is met.
- **The rules decide.** Rules live in YAML files called rule packs, organized by law, not by business. A new kind of business reuses the same packs.
- **No AI writes the report.** Explanations come from the rule files and the summary from a template. The same check gives the same report, word for word.
- **A person has the last word.** Every finding can be reviewed. Disagreeing needs a comment, and the checker's original result is always kept. Reviews and sign-offs expire when a result or a rule changes.

It is a fixed workflow, not an agent: every step is the same each time, in the same order.

### Rules checked today

17 rules in three packs, reviewed against the official texts on November 20, 2026:

| Pack | Rules | Examples |
|---|---|---|
| Privacy | 9 | PIPEDA, Quebec private sector act s. 12.1 (automated decisions), Bill C-36 (proposed) |
| Ontario hiring | 1 | Employment Standards Act, AI disclosure in job postings |
| Federal government | 7 | Directive on Automated Decision-Making |

Every rule has a weight: **law** and **mandatory policy** can be "not met"; **good practice** is "suggested"; a **proposed** bill is "coming". Even a reviewer cannot mark a bill "not met". Every report ends with a coverage note listing what is not checked yet.

## Responsible AI choices

| Choice | Why |
|---|---|
| The AI only reads, the rules decide | Results are repeatable and every one can be traced to a rule |
| Each fact shows where it came from | The reviewer knows what to double-check |
| Rule by rule results, no overall score | A single score hides which law is at stake |
| Bills shown as "coming", never "not met" | A bill is not law, and the app must not say otherwise |
| Human review with required comments | The person decides, and every override can be explained |
| Audit log written in pen | Every review and download is recorded, never edited |
| Coverage note on every report | The app says what it does not check |
| Bilingual from day one | Both official languages, on screen and in the PDF |

## Known limits

- **Not legal advice.** It points to the rules and the sources; a lawyer has the final say.
- **Three rule packs only.** Other provinces and sectors are listed as "coming next" in the coverage note.
- **The impact level is an estimate** from five questions, inspired by the federal Algorithmic Impact Assessment. It is not the official AIA.
- **PIPEDA's scope is simplified**: who is covered is decided from a few facts, not the full legal test.
- **No login.** The reviewer types their name, so the app cannot prove who reviewed.
- **Online, saved data does not last.** Streamlit Cloud wipes the reviews and audit log when the app restarts. Download the PDF to keep a record.
- **The "Bill C-36" switch is a demo aid.** It is shared by everyone using the online app at the same time.

## Run it on your computer

```
pip install -r requirements.txt
streamlit run app/main.py
```

The app runs in demo mode without any key. To read your own descriptions, copy `.env.example` to `.env` and add an [OpenRouter](https://openrouter.ai) key. Run the tests with `pytest`.

### Put it online (Streamlit Cloud)

1. At [share.streamlit.io](https://share.streamlit.io), create an app from this repo. Main file: `app/main.py`.
2. In the app's **Settings > Secrets**, paste the lines from `.streamlit/secrets.toml.example` with your key. Use a separate key with a low spending limit.

## Project structure

- `app/` the Streamlit app (screens and logic)
- `rules/` rule packs in YAML, one file per pack, plus questions and impact points
- `data/` demo AI systems and saved demo answers
- `tests/` automatic tests
- `docs/` learning guide: architecture, roadmap, step-by-step tasks, decisions, glossary

New here? Start with [docs/README.md](docs/README.md). It explains how the app was designed and built, step by step, for readers who are not developers.

## Built with

Python, Streamlit, YAML, reportlab, an AI model through OpenRouter (Claude Haiku by default), pytest.

Built by Kawtar Salik, with AI-assisted coding.
