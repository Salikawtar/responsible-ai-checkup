# Step 6: Reviewer and audit log

**Status:** Not started · **Model:** Opus, medium

## Goal
Let a human accept, reject, change or comment on each finding, and log every action.

## Tasks
- [ ] Buttons on each finding: accept, reject, change, comment
- [ ] Each click writes one line to the audit log
- [ ] Audit log viewer screen
- [ ] "Rule changed" alert: when a rule pack changes, flag systems that need a new check

## What you learn
- **Human in the loop**: why a person makes the final call.
- **Accountability**: how a log lets you explain any decision later.

## Files
`app/pages/review.py`, `app/audit.py`

## Done when
Every reviewer action shows up in the log with who, what and when.
