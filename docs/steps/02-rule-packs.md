# Step 2: Rule packs

**Status:** Not started · **Model:** Fable, or high effort (legal accuracy)

## Goal
Turn Canadian rules into YAML files the checker can apply.

## Why it matters
This is the heart of the app. A wrong rule means a wrong report card.

## Tasks
- [ ] Agree on the rule format (see the example below)
- [ ] Add a `binding` label to every rule: law, good_practice, or proposed
- [ ] Ontario hiring pack (HireFast demo, written first)
- [ ] Privacy pack: PIPEDA and Quebec Law 25 automated decisions
- [ ] Federal government pack: Policy on Service and Digital, Directive on Automated Decision-Making, Algorithmic Impact Assessment
- [ ] Impact level: short AIA-inspired questions giving I to IV (federal) or low / medium / high (others), marked as an estimate
- [ ] Human rights: review questions, not pass/fail
- [ ] Proposed bills (C-36, C-34) labelled `proposed`
- [ ] List of "coming next" packs, used for the coverage note
- [ ] Each rule: source link, date checked, applies_if, requirement, follow-up question (EN/FR), fix
- [ ] Kawtar reviews every rule against its official source
- [ ] Test: every rule file loads and has all required fields

## Scope decisions
See decisions D11 to D15 in [decisions.md](../decisions.md): three packs in depth, binding labels, AIA-inspired impact level, human rights as review questions, coverage note.

## The six steps for each rule
1. Read the official source
2. Write it in plain words
3. Say when it applies
4. List the facts needed
5. Write the follow-up question for each missing fact
6. Write the evidence and the fix

## Example (draft shape, not yet verified)
```yaml
id: ON-ESA-AI-DISCLOSURE
pack: ontario-hiring
title:
  en: Say in job postings when AI screens applicants
  fr: Indiquer dans les offres d'emploi l'usage de l'IA
source:
  law: Employment Standards Act, 2000 (Ontario)
  in_force: 2026-01-01
applies_if:
  province: ON
  sector: employment
  employee_count: ">= 25"
requirement:
  posting_discloses_ai: true
follow_up:
  - fact: employee_count
    en: How many employees does your company have?
    fr: Combien d'employés compte votre entreprise?
fix:
  en: Add a line to every public job posting saying AI is used to screen applicants.
binding: law          # or: good_practice, proposed
checked_on: 2026-11-12
```

## What you learn
- How to turn legal text into checkable conditions.
- Why every rule needs a source: so anyone can verify it.

## Files
`rules/*.yaml`, `app/rules.py`, `tests/test_rules.py`

## Done when
All packs load, every rule has a source and a follow-up question, and Kawtar has reviewed them.
