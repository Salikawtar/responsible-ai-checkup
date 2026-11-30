# Step 8: Ship it

**Status:** In progress · **Model:** Opus, medium

## Goal
Put the app online and make the repo ready for judges and recruiters.

## Tasks

### Done on GitHub (Nov 30, 2026)
- [x] `app/model.py` reads the key from Streamlit secrets too (3 new tests, 124 in total)
- [x] Library versions fixed in `requirements.txt`
- [x] `.streamlit/secrets.toml.example` shows what to paste online
- [x] README rewritten: problem, demo, how it works, responsible AI choices, limits
- [x] `docs/architecture.md` updated to the final structure
- [x] Decision D34 written

### Kawtar's account steps (done Nov 30, 2026)
- [x] Create a separate OpenRouter key with a low spending limit
- [x] Deploy on Streamlit Cloud (main file `app/main.py`), paste the key in Settings > Secrets
- [x] Put the live link at the top of the README
- [x] Try the live app: the four examples, the Bill C-36 switch, a PDF in EN and FR

### Show it
- [x] Demo video (3 min, HireFast, LoanQuick and the C-36 switch, review): https://youtu.be/urkn6mAt-IY, shown in the README, script in `docs/visual/demo-video-script.md`
- [ ] Add the learning videos to `docs/visual`
- [x] Check no key was ever committed, then make the repo public
- [ ] Rehearse the demo
- [x] Decide on D19 (simplified PIPEDA scope): accepted, kept as a stated limit
- [x] Report card layout: keeps scrolling (D36)

## Before, now, result
- **Before:** the app ran only on Kawtar's laptop.
- **Live:** https://responsible-ai-checkup.streamlit.app/
- **Now:** the same code runs online, with the key kept in Streamlit's Secrets box.
- **Result:** a link anyone can open, and a README that tells the story in two minutes.

## What you learn
- **Secrets:** a password or key the app needs but the code must never contain. On a laptop it sits in `.env`; online it sits in the host's Secrets box. The code looks in both.
- **Pinned versions:** `streamlit==1.67.0` instead of `streamlit` means every install gets the same version, so the online app behaves like the tested one.
- **Ephemeral storage:** online, the app's files are temporary. A restart gives a fresh copy of the repo, so anything written while running is lost.

## Files
- `app/model.py`, `tests/test_model.py`, `requirements.txt`, `.streamlit/secrets.toml.example`
- `README.md`, `docs/architecture.md`, `docs/decisions.md`, `docs/roadmap.md`

## Done when
A public link works and the README tells the story in under two minutes.
