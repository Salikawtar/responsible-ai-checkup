# Step 3: Intake and follow-up questions

**Status:** Not started · **Model:** Opus, medium

## Goal
Let the user describe a tool in plain words, extract facts with the AI model, then ask only the missing questions.

## Tasks
- [ ] Intake screen with a text box
- [ ] Prompt that asks the AI model to return facts plus their source (description, guessed, missing)
- [ ] Confirm screen: user corrects the facts
- [ ] Find which rules might apply and which facts they still need
- [ ] Show 3 to 6 follow-up questions, each with "why we ask"
- [ ] Store the API key in `.env`, never in the code
- [ ] Test with the three demo descriptions

## What you learn
- **Prompting for structured output**: asking a model for data, not prose.
- **Provenance**: tagging where each fact came from.
- **Secrets**: why API keys live in `.env` and `.gitignore`.

## Files
`app/pages/intake.py`, `app/model.py`, `app/followup.py`, `.env` (not uploaded)

## Done when
HireFast's description produces the right facts and the employee-count question appears.
