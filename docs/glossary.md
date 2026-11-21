# Glossary

| Term | Plain meaning | Easy to confuse with |
|---|---|---|
| Rule | One requirement, for example "say in job postings when AI screens applicants" | Rule pack |
| Rule pack | A file of related rules, for example all Ontario hiring rules | Rule |
| Registry | The list of AI systems and their facts (what they are) | Audit log |
| Audit log | The record of what people did (who approved what, when) | Registry |
| Fact | One piece of information about a system, for example "province: ON" | Evidence |
| Evidence | The quote or answer that supports a finding | Fact |
| Not met | We know the rule is broken | Can't tell |
| Can't tell | A needed fact is missing | Not met |
| In force | The rule is law now | Proposed |
| Proposed | A bill that is not law yet, shown as "coming" | In force |
| YAML | A simple text format for settings and rules, readable by people | JSON |
| JSON | A text format for data, easier for code than for people | YAML |
| Streamlit | A Python library that turns scripts into web screens | |
| Commit | A saved snapshot of the project with a message | Push |
| Push | Sending your commits to GitHub | Commit |
| Test (pytest) | A small script that checks the code gives the expected answer | |
| Binding label | How strong a rule is: law, mandatory policy, good practice, or proposed | Verification level |
| Verification level | How well we checked a rule: official or secondary | Binding label |
| Impact level | An estimate of how much is at stake, inspired by the federal AIA | Official AIA level |
| applies_if | The conditions that make a rule relevant | requirement |
| requirement | What must be true to pass a rule that applies | applies_if |
| API key | A secret code that lets the app use a paid AI model. Kept in `.env`, never uploaded | Password |
| Demo mode | The app runs without a key, using saved answers for three examples | Model mode |
| Prompt | The instructions sent to the AI model | Description |
| Provenance | Where a fact came from: description, guessed, or answer | Evidence |
| Workflow | Fixed steps where the model does one job | Agent |
| Agent | An AI that chooses its own next steps and tools | Workflow |
