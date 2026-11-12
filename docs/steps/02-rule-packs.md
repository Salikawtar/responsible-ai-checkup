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

## Where each rule comes from

| Rule | Source | Checked how |
|---|---|---|
| ON-ESA-AI-DISCLOSURE | Ontario ESA Part III.1 and O. Reg. 476/24, in force Jan 1, 2026 | Official Ontario guide. Section number and 25-employee exemption from law firm summaries |
| PIPEDA-ACCOUNTABILITY, -CONSENT, -SAFEGUARDS, -OPENNESS | PIPEDA Schedule 1, principles 1, 2-3, 7, 8 | Official Privacy Commissioner page |
| QC-12.1-INFORM, -HUMAN-REVIEW | Quebec private sector privacy act, s. 12.1, in force Sept 22, 2023 | Secondary (law firm summaries) |
| OPC-GENAI-DISCLOSE | Privacy commissioners' generative AI principles (2023) | Secondary (not opened in this session) |
| C36-ADM-EXPLANATION | Bill C-36, tabled June 15, 2026, not law | Secondary (law firm summaries) |
| DADM-PEER-REVIEW | Directive on Automated Decision-Making | Official federal Guide to Peer Review |
| Other DADM rules | Directive on Automated Decision-Making, s. 6 and Appendix C | Secondary (Treasury Board's Nov 2024 text comparison) |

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
