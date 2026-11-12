# Step 4: Checker

**Status:** Not started · **Model:** Opus, medium

## Goal
Apply each rule to the facts and return a result.

## Tasks
- [ ] Write tests first with the expected HireFast, AskMaple and BenefitCheck results
- [ ] `applies()`, `missing()`, `met()` for each rule
- [ ] Two passes: before and after follow-up answers
- [ ] Proposed rules return "coming", never "not met"
- [ ] Each result keeps its evidence and confidence

## What you learn
- **Test-first**: write what the right answer is, then build until the test passes.
- **Rule engine**: logic kept separate from the rules themselves.

## Files
`app/checker.py`, `tests/test_checker.py`

## Done when
All demo cases give the expected results.
