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
| Report card | One row per rule with a traffic light, evidence, source, confidence, fix | Easy for a non-technical audience |
| Reviewer | A person accepts, rejects, changes or comments on each finding | The AI helps, a human decides |
| PDF | Downloadable report in English or French | Something to attach or send |

### Storage (behind the scenes)

| Part | What it holds | Format |
|---|---|---|
| Registry | The AI systems being checked and their facts | `data/registry.json` |
| Rule packs | The rules, grouped by law, plus follow-up questions, impact points, review questions and the coming-next list | `rules/*.yaml` |
| Audit log | Every reviewer action, never edited or deleted | `data/audit_log.jsonl` |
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

Proposed laws (for example Bill C-36) are shown as "coming", never as "not met".

## Tech stack

| Tool | Role |
|---|---|
| Python | The language for everything |
| Streamlit | Turns Python into web screens |
| YAML | Human-readable rule files |
| An AI model through an API | Reads the description, drafts explanations |
| pytest | Automatic tests |
| Streamlit Cloud | Free hosting for the demo |

## Planned folder layout

```
responsible-ai-checkup/
  app/          screens and logic
    locales/    EN and FR text
  rules/        one YAML file per rule pack
  data/         demo systems, audit log
  tests/        automatic tests
  docs/         this learning guide
```

This layout will grow as we build. Each step file says which files it adds.
