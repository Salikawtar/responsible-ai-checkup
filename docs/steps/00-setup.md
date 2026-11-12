# Step 0: Setup

**Status:** In progress · **Model:** Opus, medium

## Goal
Create the project folder, the GitHub repository, and a starter app that runs.

## Why it matters
Every later step needs a home. A clean structure from the start makes the repo easy to read for judges, recruiters and you.

## Tasks
- [x] Create `C:\dev\responsible-ai-checkup` with `app`, `rules`, `data`, `tests`
- [x] Add `README.md`, `.gitignore`, `requirements.txt`
- [x] Add a starter screen (`app/main.py`) and one test
- [x] Create the private GitHub repo and push the first commit
- [x] Add the `docs/` learning guide
- [ ] Create a virtual environment and install requirements
- [ ] Run the starter app with `streamlit run app/main.py`
- [ ] Run the test with `pytest`

## What you learn
- **Repository**: the project's online home, with full history of every change.
- **.gitignore**: tells Git which files never to upload (for example API keys in `.env`).
- **requirements.txt**: the list of Python libraries the app needs, so anyone can install them in one command.
- **Virtual environment**: a private box of libraries for this project, so it does not clash with your other projects.

## Files
`README.md`, `.gitignore`, `requirements.txt`, `app/main.py`, `tests/test_setup.py`, `docs/`

## Done when
The starter screen opens in the browser and `pytest` shows 1 passed.
