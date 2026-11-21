# Step 5: Report card

**Status:** Built, waiting for Kawtar to try it · **Model:** Fable, medium

## Goal
Show the checker's results as a report card a non-technical person can read: what needs attention, why, on what evidence, and what to do.

## Why it matters
Step 4 produced correct results, but as a plain table. A person skimming it could not tell "not met" from "met" at a glance, and had to guess what to do next. The report card is what the user, and the Build Lab audience, will actually see.

Think of the sheet the nurse hands you at the end: the important things first, each with a short explanation and what to do about it.

## Tasks
- [x] Summary sentence and counts at the top, with the impact level
- [x] One card per rule with a coloured result
- [x] What needs attention first, rules that do not apply folded away
- [x] A fix on every card where there is something to do
- [x] "Can't tell yet" cards list the question to answer and why
- [x] "Not applicable" cards say which fact ruled the rule out
- [x] Evidence and source on demand: the facts used, where each came from, the words from the description
- [x] Human rights review questions, coverage note, "not legal advice"
- [x] EN and FR
- [x] The report content is built separately from the screen, so the PDF (step 7) will show the same thing
- [x] Tests: 14 new ones, 99 in total
- [ ] Kawtar tries it on the four examples

## How the report is organized

| Section | What is in it | Colour |
|---|---|---|
| Needs attention | Not met, partly met | Red, orange |
| Can't tell yet | A fact is missing | Violet |
| Worth preparing | Coming (a bill), suggested (good practice) | Blue |
| In good shape | Met, ready ahead of time | Green |
| Rules that do not apply | Folded away, with the reason | Gray |

Red is used only for a real failure of a binding rule. A bill or a good practice never shows in red.

## What a card shows

```
[Not met]  Let the person present their observations to a staff member (Quebec)
Law in force
The person must be given the opportunity to submit observations to a member of
the business's staff who is in a position to review the decision.
How to fix: Set up a contact point and train a staff member who has the authority
to change the automated decision.
> Evidence and source
    Province: QC · from your description · "our credit union in Quebec"
    A person can review the result: No · from your answer
    Confidence: to confirm. A guessed fact was used, please check it.
    Source: Act respecting the protection of personal information..., s. 12.1
    Checked against an official source · Checked on 2026-11-20
```

## How each file works

### `app/report.py`: the content
- `build_report(system, lang)` runs the checker and returns the whole report as plain data: summary, counts, groups of cards, coverage note, review questions.
- It draws nothing. That is why it can be tested without a screen, and why the PDF in step 7 can reuse it.
- Every sentence comes from a rule file or a fixed template.

### `app/report_view.py`: the drawing
- Takes the report data and draws it with Streamlit: coloured labels, bordered cards, a fold for the evidence.

### Where you see it
- At the end of a new check-up.
- On the "AI systems" tab: pick a system and switch on "Show the report card".

## A design choice: no AI writes the report
The earlier plan had the AI model draft the plain-language explanations. In this step the explanations come from the rule files, written once and reviewed, and the summary sentence comes from a template.
- **Why:** the same check always gives the same report, word for word. Nothing in the report can be invented by a model.
- **Honest counter-argument:** the wording is less tailored. Every tool that fails a rule reads the same explanation. A model could adapt it to the tool, at the cost of repeatability.

## Responsible AI choices in this step
- **Evidence on every result:** which facts, and whether each was stated, answered or guessed.
- **Guesses are flagged:** a card that rests on a guessed fact says so.
- **Uncertainty is its own colour:** "can't tell" is not shown as a failure.
- **No false all clear:** the coverage note and the disclaimer are on every report, even when no rule applies.

## Easy to confuse
- **`report.py` vs `report_view.py`:** the first decides what the report says. The second decides how it looks.
- **Checker vs report:** the checker decides the results. The report only presents them.
- **Summary sentence vs score:** the summary counts rules. It is not a grade.

## What you learn
- Separating content from presentation, so two outputs (screen and PDF) stay consistent.
- Designing for a reader who skims: summary first, detail on demand.

## How to try it on your laptop
```
git pull
del data\registry.json
pytest
streamlit run app/main.py
```
"New check-up": click LoanQuick and go through to the end. Open "Evidence and source" on a card.

## Done when
The four examples show a clear report in both languages, with fixes on the cards that need them.
