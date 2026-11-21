# Step 4: Checker

**Status:** Built, waiting for Kawtar to try it · **Model:** Fable, medium

## Goal
Apply each rule to a tool's facts and give a result, with the evidence behind it.

## Why it matters
This is where facts and rules finally meet. Steps 1 to 3 collected facts and wrote rules. The checker is the part that says "met" or "not met", and it must give the same answer every time for the same facts.

Think of the nurse comparing your answers with the rule book: for each line she first asks "does this apply to you?", and only then "did you do it?".

## Tasks
- [x] Write the tests first, with the expected results for HireFast, LoanQuick and BenefitCheck
- [x] `check_rule()`: one rule, one system, one finding
- [x] `run_check()`: all 17 rules, with counts, impact level, coverage note and review questions
- [x] Two passes: before and after the follow-up answers
- [x] Proposed rules show "coming", good practice shows "suggested", never "not met"
- [x] Each finding keeps its evidence, where each fact came from, and a confidence level
- [x] A simple results list on the summary screen and on the AI systems tab
- [x] Each check is written in the audit log
- [x] LoanQuick added as a fourth example (Quebec, automated loans)
- [x] "Quebec privacy law, general duties" added to the not-checked list
- [x] Tests: 19 new ones, 85 in total
- [ ] Kawtar tries the four examples

## The two questions, in order

```
1. Does the rule apply?        no         -> Not applicable
                               can't say  -> Can't tell yet (lists what is missing)
2. Is the requirement true?    yes        -> Met
                               no         -> Not met
                               partly     -> Partly met
                               can't say  -> Can't tell yet
```

## How the label changes a "no"

| Label of the rule | A "yes" shows as | A "no" shows as |
|---|---|---|
| Law in force | Met | Not met |
| Mandatory policy | Met | Not met |
| Good practice | Met | Suggested |
| Proposed bill | Ready for it | Coming, get ready |

Only the first two can ever show "not met". A test checks this for every rule.

## Worked example: LoanQuick

| Rule | Facts used | Result |
|---|---|---|
| Tell the person the decision is automated (Quebec) | told: yes | Met |
| Let a staff member review the decision (Quebec) | review available: no | Not met |
| Explain the decision on request (Quebec) | can explain: no | Not met |
| Be ready to explain automated decisions (Bill C-36) | can explain: no | Coming, get ready |
| The other 13 rules | wrong province, sector or type of organization | Not applicable |

**What this shows:** the same "no" (cannot explain) is "not met" under Quebec law and "coming" under a bill. The fact is the same. The weight of the rule is different.

## What a finding contains

```python
{
  "rule": {...},                    # the rule itself, with its source and fix
  "status": "not_met",
  "evidence": [                     # the facts the result rests on
    {"fact": "province", "value": "ON", "source": "description", "part": "applies_if"},
    {"fact": "posting_discloses_ai", "value": False, "source": "answer", "part": "requirement"},
  ],
  "missing": [],                    # for "can't tell": the facts that would settle it
  "ruled_out_by": [],               # for "not applicable": the facts that rule it out
  "confidence": "high",             # "check" when a guessed fact is involved
}
```

## How each file works

### `app/checker.py`
- `check_rule(system, rule)` answers the two questions and builds the finding.
- `run_check(system)` checks all 17 rules and adds the counts, the impact level, the coverage note and the human rights questions.
- `changes_from_answers(system)` runs the check twice, once with the facts from the description only and once with the answers, and lists which results the answers settled.
- No AI is used anywhere in this file.

### `app/results_view.py`
A simple list: counts at the top, then one row per rule, what needs attention first. Rules that do not apply are hidden unless you tick a box. The full report card is step 5.

## Test-first, in practice
`tests/test_checker.py` was written before `checker.py`. Each test describes a tool and the result the report must show, for example "a small employer is not applicable, not failed". The checker was then written until all 19 passed.

## Responsible AI choices in this step
- **Repeatable:** the same facts always give the same result.
- **Explainable:** every result points to a rule and to the facts used.
- **Fair about uncertainty:** an unknown fact gives "can't tell", never "not met".
- **Honest about limits:** the coverage note lists what was not checked. For a Quebec business it now says Quebec's general privacy duties are not checked.
- **Guesses are flagged:** a result that rests on a guessed fact is marked for a person to double-check.

## Easy to confuse
- **Not applicable vs not met:** not applicable means the rule is not about you. Not met means it is about you and you did not do it.
- **Can't tell vs not met:** can't tell means a fact is missing. It is not a failure.
- **Coming vs not met:** coming is for a bill. Nothing is broken today.
- **Checker vs AI model:** the model read the description in step 3. The checker is ordinary code and uses no AI.

## What you learn
- **Test-first:** write what the right answer is, then build until the test passes.
- **Rule engine:** the logic (`checker.py`) is separate from the rules (`rules/*.yaml`). Adding a rule needs no new code.

## How to try it on your laptop
```
git pull
del data\registry.json
pytest
streamlit run app/main.py
```
- "New check-up": click **LoanQuick**, go through the stages, and look at the results at the end.
- "AI systems": pick a system and open **Check this system**.

## Done when
The four examples give the expected results, and each check appears in the audit log.
