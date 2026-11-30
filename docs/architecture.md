# Architecture

## The main idea

The user describes an AI tool in plain words. The app turns that description into facts, asks about missing facts, checks the facts against Canadian rules, and shows a report card that a human reviews.

The key design choice: **the AI model reads words, but the rules decide pass or fail.** This keeps results repeatable and explainable.

## The flow

```mermaid
flowchart LR
    A[1. Intake<br/>describe the tool] --> B[2. Follow-up questions<br/>fill missing facts]
    B --> C[3. Checker<br/>apply the rules]
    C --> D[4. Report card<br/>traffic lights]
    D --> E[5. Reviewer<br/>human sign-off]
    E --> F[6. PDF report]

    R[(Registry<br/>AI systems)] -.-> A
    P[(Rule packs<br/>YAML)] -.-> B
    P -.-> C
    L[(Audit log)] -.-> E
    M{{AI model}} -.-> A
```

## The parts

### Screens (what the user sees)

| Part | What it does | Why |
|---|---|---|
| Intake | User types a paragraph. The AI model extracts facts and tags each one: from description, guessed, or missing | People explain in sentences, not forms |
| Follow-up questions | Asks only about missing facts that change a result (usually 3 to 6) | Avoids a long form and avoids a report full of "can't tell" |
| Checker | Runs twice: once on the description, once after the answers | Shows how answers changed the result |
| Report card | A count at the top, then one row per rule with the result, evidence, source and fix. Written from rule files and templates, no AI (D28) | Easy for a non-technical audience, and the same check gives the same words |
| Reviewer | A person accepts, changes or sets aside each finding (a comment is required to disagree), then signs off | The AI helps, a human decides |
| PDF | Downloadable report in English or French | Something to attach or send |

### Storage (behind the scenes)

| Part | What it holds | Format |
|---|---|---|
| Registry | The AI systems being checked and their facts | `data/registry.json` |
| Rule packs | The rules, grouped by law, plus follow-up questions, impact points, review questions and the coming-next list | `rules/*.yaml` |
| Audit log | Every reviewer action and PDF download, never edited or deleted | `data/audit_log.jsonl` |
| Translations | Every label in EN and FR | `app/locales/*.json` |

## How the checker decides

For each rule:

```
Does the rule apply?          no  -> Not applicable
Is a needed fact missing?     yes -> Can't tell (and ask a follow-up)
Is the requirement true?      yes -> Met
                              part-> Partly met
                              no  -> Not met
```

How a "no" is shown depends on the rule's weight (D26): a law or mandatory policy is "not met", a good practice is "suggested", a proposed bill (for example Bill C-36) is "coming", never "not met".

## Tech stack

| Tool | Role |
|---|---|
| Python | The language for everything |
| Streamlit | Turns Python into web screens |
| reportlab | Builds the PDF |
| YAML | Human-readable rule files |
| An AI model through OpenRouter | Reads the description, and nothing else |
| pytest | Automatic tests |
| Streamlit Cloud | Free hosting for the demo |

## Folder layout

```
responsible-ai-checkup/
  app/
    main.py            the app: sidebar, list of systems, report cards
    intake_screen.py   the "New check-up" screen: describe, confirm, answer
    model.py           the only place the app talks to the AI model
    followup.py        works out which follow-up questions to ask
    conditions.py      decides if a rule's conditions are true, false or unknown
    checker.py         applies every rule to one system
    impact.py          estimates the impact level
    report.py          builds the report card content as plain data
    report_view.py     draws the report card on screen, with the review controls
    export_pdf.py      draws the same content as a PDF
    review.py          reviews, sign-offs and when they expire
    audit.py           the audit log
    registry.py        the AI systems being checked and their facts
    rules.py           loads and checks the rule packs
    i18n.py, locales/  English and French text
  rules/               rule packs, questions, impact points, review questions, coming next
  data/                demo systems and saved demo answers (registry and audit log are created when the app runs)
  tests/               automatic tests
  docs/                this learning guide
  .streamlit/          example of the online secrets
```

## Where it runs

| Place | Where the key lives | What lasts |
|---|---|---|
| A laptop | `.env` | Everything in `data/` |
| Streamlit Cloud | The app's Secrets box | Nothing: `data/registry.json` and the audit log are wiped when the app restarts |

`app/model.py` looks for the key in the environment first, then in Streamlit secrets, then in `.env`.
