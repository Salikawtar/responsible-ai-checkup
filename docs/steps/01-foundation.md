# Step 1: Foundation

**Status:** Next · **Model:** Opus, medium

## Goal
Build the data the app runs on: the registry, the three demo systems, the audit log and EN/FR text.

## Why it matters
The checker and screens all read from these. If the data shape is clear, every later step is easier.

## Tasks
- [ ] Define what a "system" record looks like (the fields the rules need)
- [ ] Write the three demo systems: HireFast, AskMaple, BenefitCheck
- [ ] Build `registry.py` to load, add and update systems
- [ ] Build `audit.py`: add-only log, one line per action
- [ ] Add `app/i18n/en.json` and `fr.json` and a language switch
- [ ] Tests: demo systems load, log never loses or edits entries, every EN label has an FR label

## What you learn
- **Data model**: deciding the fields before writing logic.
- **Unknown vs false**: `null` means "we don't know", which is different from `false`. This is what triggers follow-up questions later.
- **Append-only log**: why audit records are never edited.

## Files
`data/registry.json`, `app/registry.py`, `app/audit.py`, `app/i18n/`, `tests/`

## Done when
The app shows the three demo systems in EN and FR, and all tests pass.
