# Step 6: Reviewer and "a rule changed" alert

**Status:** Built, waiting for Kawtar to try it · **Model:** Fable, medium

## Goal
Give a person the final word on every finding, record each decision, and warn when a rule changes after a system was checked.

## Why it matters
Until now the report was the checker's opinion. A responsible tool does not let software have the last word: a person reviews, can disagree, and signs. And rules change. A report from last month can be out of date without anyone noticing.

Think of the doctor who reads the nurse's sheet, corrects what needs correcting, and signs it. And of the clinic that calls you back when a guideline changes.

## Tasks
- [x] Three decisions on each finding: accept, change, set aside
- [x] A comment is required to change or set aside
- [x] The reviewer's name is required, and every decision goes in the audit log
- [x] The report shows the result after the review, and keeps what the checker said
- [x] Even a reviewer cannot mark a bill or a good practice as "not met"
- [x] A review goes stale when the result or the rule changes
- [x] Progress bar and sign-off, only when every finding that applies is reviewed
- [x] "A rule changed" alert, with what it does to the result, and a "Re-check and update" button
- [x] A "what if Bill C-36 becomes law" switch to show the alert in the demo
- [x] Tests: 17 new ones, 116 in total
- [ ] Kawtar tries it

## The three decisions

| Decision | Meaning | Comment | What the report shows |
|---|---|---|---|
| Accept | I agree with this result | Optional | The same result, marked "Accepted by ..." |
| Change | The result should be different | Required | The new result, plus "The checker said ..." |
| Set aside | This finding should not count | Required | "Set aside by reviewer", in its own section |

## When a review stops counting
A review records two things from the moment it was made: the result the person saw, and a fingerprint of the rule. If either one changes later, the review is marked "please review again", and a sign-off no longer holds.

Example: the reviewer accepts "not met" for LoanQuick's staff review. The credit union then opens a review desk and the fact changes to yes. The result becomes "met", and the old acceptance no longer applies.

## The fingerprint of a rule
A short code built from what decides a result: the rule's weight, when it applies, what it requires, and when it came into force. Rewording the explanation does not change it. Changing "proposed" to "law" does.

```python
rules.fingerprint(rule)        # for example "3f9a1c0b7d2e"
```

## "A rule changed": how the alert works

Before → now → result:
- **Before:** at each check, the app saves a snapshot: every rule's fingerprint and result.
- **Now:** when a report is opened, the app compares the saved fingerprints with the current rules.
- **Result:** if one differs, the report shows what changed and what it does to the result, and the AI systems tab lists the systems to re-check.

### Showing it in the demo
The sidebar has a switch, "Bill C-36 becomes law". It changes that one rule in memory only. Nothing is written to the rule files.

For LoanQuick with "cannot explain decisions":

| | Weight of the rule | Result |
|---|---|---|
| Before | Proposed, not law yet | Coming, get ready |
| With the switch on | Law in force | Not met |

"Re-check and update" saves a new snapshot, clears the alert, and writes a line in the audit log. The review of that rule must be done again.

## How each file works

### `app/review.py`
- `record()` saves one decision and refuses it if the name or a required comment is missing.
- `effective_status()` gives the result after the review. The report uses it.
- `progress()` and `sign_off()` handle the sign-off.
- `take_snapshot()` and `rule_changes()` handle the alert.

### `app/rules.py`
- `fingerprint(rule)` and the "what if" simulation.

### `app/report.py` and `app/report_view.py`
- The report data now carries each review, the progress, the sign-off and the rule changes. The screen adds a "Review this finding" fold on each card.

## What goes in the audit log
```json
{"who": "Kawtar", "action": "review_change", "system": "loanquick",
 "details": {"rule": "QC-12.1-HUMAN-REVIEW", "checker_result": "not_met",
             "new_result": "met", "comment": "A review desk opened on Nov 15."}}
{"who": "Kawtar", "action": "sign_off", "system": "loanquick", "details": {"findings_reviewed": 4}}
{"who": "Kawtar", "action": "recheck_after_rule_change", "system": "loanquick", "details": {...}}
```

## Responsible AI choices in this step
- **A person has the last word,** and software cannot sign for them.
- **Disagreeing requires a reason,** so every override can be explained later.
- **The checker's original result is kept** next to the reviewer's, never overwritten.
- **Reviews expire** when what they were based on changes.
- **Limits on the reviewer too:** a bill cannot be marked "not met".

## Known limits
- The reviewer's name is typed in. There is no login, so the app cannot prove who reviewed. Fine for a demo, not for real use.
- The "what if" switch is shared by everyone using the app at the same time. It is a demo aid.
- Reviews are stored with the system in `data/registry.json`.

## Easy to confuse
- **Set aside vs not applicable:** not applicable is the checker saying the rule is not about you. Set aside is a person deciding the finding should not count, with a reason.
- **Review vs sign-off:** a review is about one finding. The sign-off is about the whole report.
- **Stale review vs rejected review:** stale means the facts or the rule moved on. Nobody rejected anything.

## What you learn
- Human-in-the-loop design: what a person can decide, what they must justify, what they cannot override.
- Change detection with a fingerprint (a hash).

## How to try it on your laptop
```
git pull
del data\registry.json
pytest
streamlit run app/main.py
```
1. "New check-up": run LoanQuick to the end.
2. Type your name under "Reviewer name", open "Review this finding" on a card, and save a decision.
3. Review all four, then click "Sign off this report".
4. In the sidebar, switch on "Bill C-36 becomes law" and look at the alert.
5. Open the "Audit log" tab.

## Done when
Every decision shows up in the audit log with who, what and when, and the alert appears when a rule changes.
