# Step 2: Rule packs

**Status:** Built, waiting for Kawtar's legal review · **Model:** Fable, medium

## Goal
Turn Canadian rules into files the app can read, with a source and a plain-language fix for each rule.

## Why it matters
This is the heart of the app. A wrong rule means a wrong report card. So every rule carries its source, the date it was checked, and how well it was checked.

Think of the rule book for the nurse's office: before any check-up, we write down what "healthy" means, where that definition comes from, and what to ask the patient.

## Tasks
- [x] Agree on the rule format
- [x] Add a `binding` label to every rule
- [x] Ontario hiring pack (1 rule)
- [x] Privacy pack: PIPEDA (4 rules), Quebec Law 25 automated decisions (2 rules), 1 good practice, 1 proposed rule (Bill C-36)
- [x] Federal government pack: Directive on Automated Decision-Making (7 rules)
- [x] Impact level: short AIA-inspired estimate
- [x] Human rights: review questions, not pass/fail
- [x] List of "coming next" packs, used for the coverage note
- [x] One follow-up question per fact, in EN and FR
- [x] 22 new facts added to the registry (32 in total), in three groups
- [x] New "Rule packs" tab on the screen
- [x] Tests: every rule is complete, bilingual, and only uses real facts (33 tests in total)
- [ ] Kawtar reviews every rule against its official source (checklist below)

## What was built

| File | What it holds |
|---|---|
| `rules/ontario-hiring.yaml` | 1 rule: say in public job postings when AI screens applicants |
| `rules/privacy.yaml` | 8 rules: PIPEDA, Quebec, generative AI guidance, Bill C-36 |
| `rules/federal-government.yaml` | 7 rules from the Directive on Automated Decision-Making |
| `rules/questions.yaml` | The follow-up question for each fact, EN and FR |
| `rules/impact-level.yaml` | The points used to estimate the impact level |
| `rules/review-questions.yaml` | 4 human rights questions for a person to review |
| `rules/coming-next.yaml` | 8 packs not built yet, for the coverage note |
| `app/rules.py` | Reads the packs and refuses incomplete rules |
| `app/impact.py` | Works out the estimated impact level |

## Anatomy of a rule

```yaml
- id: ON-ESA-AI-DISCLOSURE
  title: {en: ..., fr: ...}          # one line, shown on the report card
  binding: law                       # how binding it is (see below)
  source:                            # where it comes from
    name: Employment Standards Act, 2000 (Ontario), Part III.1, and O. Reg. 476/24
    citation: ESA s. 8.4
    url: https://www.ontario.ca/...
    in_force: 2026-01-01
  verification:                      # how well we checked it
    level: official                  # or: secondary
    note: ...
  applies_if:                        # ALL of these must be true for the rule to apply
    province: ON
    sector: employment
    advertises_jobs_publicly: true
    employee_count: ">= 25"
  requirement:                       # what must be true to pass
    posting_discloses_ai: true
  follow_up:                         # why we ask, if a fact is unknown
    - fact: employee_count
      why: {en: ..., fr: ...}
  explain: {en: ..., fr: ...}        # the rule in plain words
  fix: {en: ..., fr: ...}            # what to do if it is not met
```

### The four ways to write a condition
| Written as | Means |
|---|---|
| `province: ON` | equals |
| `employee_count: ">= 25"` | at least |
| `whose_info: {in: [customers, public]}` | one of |
| `province: {not_in: [QC, BC, AB]}` | none of |

`applies_if_any` is a list where at least one option must be true. PIPEDA uses it: the tool handles customer information OR the business is federally regulated.

### The four binding labels
| Label | Meaning | Can it be "not met"? |
|---|---|---|
| `law` | A statute or regulation in force | Yes |
| `mandatory_policy` | Mandatory for the federal departments it covers (Treasury Board directive) | Yes |
| `good_practice` | Regulator guidance or a voluntary code | No, shown as good practice |
| `proposed` | A bill that is not law | No, shown as coming |

## All 16 rules, with source and review status

"Review" means confirm: open the official page, compare it with the rule, and say "matches", "wording is different" or "can't find it".

### `rules/ontario-hiring.yaml` (1 rule)

| Rule | What it says | Source | Needs review? |
|---|---|---|---|
| ON-ESA-AI-DISCLOSURE | Say in public job postings when AI screens, assesses or selects applicants | [Ontario Employment Standards Act](https://www.ontario.ca/laws/statute/00e41), s. 8.4, and [O. Reg. 476/24](https://www.ontario.ca/laws/regulation/240476). In force Jan 1, 2026 | **Partly.** The rule and date are confirmed. Still to confirm: section 8.4, and the "fewer than 25 employees" exemption wording |

### `rules/privacy.yaml` (8 rules)

| Rule | What it says | Source | Needs review? |
|---|---|---|---|
| PIPEDA-ACCOUNTABILITY | Name a person responsible for privacy | [PIPEDA](https://www.priv.gc.ca/en/privacy-topics/privacy-laws-in-canada/the-personal-information-protection-and-electronic-documents-act-pipeda/p_principle/), Schedule 1, Principle 1 | No |
| PIPEDA-CONSENT | Tell people what their information is used for and get consent | PIPEDA, Schedule 1, Principles 2 and 3 | No |
| PIPEDA-SAFEGUARDS | Protect personal information | PIPEDA, Schedule 1, Principle 7 | No |
| PIPEDA-OPENNESS | Publish a privacy policy that covers the AI tool | PIPEDA, Schedule 1, Principle 8 | No |
| QC-12.1-INFORM | Tell the person when a decision is made only by automated processing | [Quebec private sector privacy act](https://www.legisquebec.gouv.qc.ca/en/document/cs/P-39.1) (P-39.1), s. 12.1. In force Sept 22, 2023 | **Yes** |
| QC-12.1-HUMAN-REVIEW | Let the person present observations to a staff member who can review the decision | Same act, s. 12.1 | **Yes** |
| OPC-GENAI-DISCLOSE | Tell people when they are talking to a generative AI tool (good practice) | Privacy commissioners' principles for generative AI (2023), openness principle | **Yes**, including the link |
| C36-ADM-EXPLANATION | Be ready to explain automated decisions (proposed) | Bill C-36, tabled June 15, 2026, not law. See [LEGISinfo](https://www.parl.ca/legisinfo/en/bills) | **Yes** |

For the four PIPEDA rules, the wording of each principle is confirmed. What was simplified is who PIPEDA covers (checklist point 8).

### `rules/federal-government.yaml` (7 rules)

All seven come from the [Directive on Automated Decision-Making](https://www.tbs-sct.canada.ca/pol/doc-eng.aspx?id=32592) (Treasury Board).

| Rule | What it says | Section | Needs review? |
|---|---|---|---|
| DADM-AIA | Complete and publish an Algorithmic Impact Assessment before launch | 6.1.1 | **Yes** |
| DADM-BIAS-TESTING | Test the data and model for bias before launch | 6.3.1 | **Yes** |
| DADM-EXPLANATION | Explain how and why the decision was made | 6.2.3, Appendix C | **Yes** |
| DADM-RECOURSE | Tell people how they can challenge the decision | 6.4.1 | **Yes** |
| DADM-NOTICE | Give notice that an automated system is involved (level 2 and up) | 6.2.1, Appendix C | **Yes** |
| DADM-PEER-REVIEW | Independent expert review, published (level 2 and up) | 6.3.6, Appendix C | **Section number only.** The rule itself is confirmed in the federal [Guide to Peer Review](https://www.canada.ca/en/government/system/digital-government/digital-government-innovations/responsible-use-ai/automated-decision-making/guide-peer-review-automated-decision-systems.html) |
| DADM-HUMAN-DECISION | A person must make the final decision (level 3 and up) | 6.3.11, Appendix C | **Yes** |

### Summary

| | Count |
|---|---|
| Rules in total | 16 |
| Confirmed, no review needed | 4 (the PIPEDA rules) |
| Partly confirmed, one detail to check | 2 (Ontario, peer review) |
| Need full review | 10 |

The files label 6 rules `official` and 10 `secondary`. This table is more precise about what is left to check.

## Kawtar's review checklist
The official pages below could not be opened from Claude's session, so these points need your eyes. Each one is a quick lookup.

- [ ] **Ontario e-Laws, O. Reg. 476/24:** confirm the exemption wording ("fewer than 25 employees on the day the posting is posted") and that "publicly advertised job posting" excludes internal postings
- [ ] **Ontario ESA:** confirm the AI disclosure is s. 8.4
- [ ] **LégisQuébec, P-39.1 s. 12.1:** confirm "exclusively automated", the timing ("not later than when it informs the person of the decision") and the right to submit observations to a staff member who can review
- [ ] **Directive on Automated Decision-Making (current version on the TBS site):** confirm section numbers 6.1.1, 6.2.1, 6.2.3, 6.3.1, 6.3.6, 6.3.11, 6.4.1
- [ ] **Directive, Appendix C:** confirm notice and peer review start at level 2, and a human must make the final decision at levels 3 and 4
- [ ] **Bill C-36 on LEGISinfo:** confirm the current stage and the automated decision provisions
- [ ] **OPC generative AI principles:** confirm the link and that openness includes telling people they are interacting with generative AI
- [ ] **PIPEDA scope:** confirm you are comfortable with the simplification (customer information, or federally regulated business; not in QC, BC, AB)

When a point is confirmed, change that rule's `verification.level` to `official`.

## Things worth understanding

**PIPEDA does not cover HireFast's job applicants.** The federal privacy law covers employee and applicant information only for federally regulated businesses (banks, airlines, telecoms). HireFast is used by an Ontario retail chain, and Ontario has no general private-sector privacy law for employees. So for HireFast the PIPEDA rules come out "not applicable", and the Ontario job posting rule is the main finding. That is accurate, and it is a good talking point in the demo.

**The impact level is our estimate, not the official one.** Five answers give points (stakes, reversibility, data sensitivity, automation, vulnerable people). BenefitCheck comes out at level 3, AskMaple at low, and HireFast has no estimate until we know whether the decision is fully automated.

**Questions live in one place.** Many rules need the same fact (for example the number of employees). The wording of the question is in `questions.yaml` once. Each rule only says why it needs the fact.

## Easy to confuse
- **`applies_if` vs `requirement`:** the first decides whether the rule is relevant at all. The second decides pass or fail. A small employer does not "fail" the Ontario rule, the rule simply does not apply.
- **`law` vs `mandatory_policy`:** a law binds everyone it covers. A Treasury Board directive binds federal departments only, and is not a statute.
- **`official` vs `secondary` verification:** official means the rule was read on a government or regulator page. Secondary means it comes from summaries and still needs confirming.

## What you learn
- How to turn legal text into conditions a program can check.
- Why every rule needs a source and a "checked on" date.
- Why honesty about what was verified is part of responsible AI.

## How to try it on your laptop
```
git pull
del data\registry.json
pytest
streamlit run app/main.py
```
Deleting `data\registry.json` resets the working copy so the demo systems pick up the new facts. Then open the "Rule packs" tab, and look at BenefitCheck's impact level.

## Done when
All packs load, every rule has a source and follow-up reasons, the tests pass, and Kawtar has gone through the review checklist.
