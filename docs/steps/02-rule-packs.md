# Step 2: Rule packs

**Status:** Done. Rules reviewed by Kawtar on Nov 20, 2026 · **Model:** Fable, medium

## Goal
Turn Canadian rules into files the app can read, with a source and a plain-language fix for each rule.

## Why it matters
This is the heart of the app. A wrong rule means a wrong report card. So every rule carries its source, the date it was checked, and how well it was checked.

Think of the rule book for the nurse's office: before any check-up, we write down what "healthy" means, where that definition comes from, and what to ask the patient.

## Tasks
- [x] Agree on the rule format
- [x] Add a `binding` label to every rule
- [x] Ontario hiring pack (1 rule)
- [x] Privacy pack: PIPEDA (4 rules), Quebec Law 25 automated decisions (3 rules), 1 good practice, 1 proposed rule (Bill C-36)
- [x] Federal government pack: Directive on Automated Decision-Making (7 rules)
- [x] Impact level: short AIA-inspired estimate
- [x] Human rights: review questions, not pass/fail
- [x] List of "coming next" packs, used for the coverage note
- [x] One follow-up question per fact, in EN and FR
- [x] 22 new facts added to the registry (32 in total), in three groups
- [x] New "Rule packs" tab on the screen
- [x] Tests: every rule is complete, bilingual, and only uses real facts (38 tests in total)
- [x] Kawtar reviews every rule against its official source (checklist below)

## What was built

| File | What it holds |
|---|---|
| `rules/ontario-hiring.yaml` | 1 rule: say in public job postings when AI screens applicants |
| `rules/privacy.yaml` | 9 rules: PIPEDA, Quebec, generative AI guidance, Bill C-36 |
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
    province: "ON"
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
| `province: "ON"` | equals (text goes in quotes) |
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

## All 17 rules, with source and review result

Kawtar reviewed the rules against the official texts on Nov 20, 2026. "Result" says what the review found.

### `rules/ontario-hiring.yaml` (1 rule)

| Rule | What it says | Type of source | Name of the source | Review result |
|---|---|---|---|---|
| ON-ESA-AI-DISCLOSURE | Say in public job postings when AI screens, assesses or selects applicants | Provincial law and its regulation | [Employment Standards Act, 2000](https://www.ontario.ca/laws/statute/00e41) (Ontario), s. 8.4(1), and [Ontario Regulation 476/24](https://www.ontario.ca/laws/regulation/r24476), s. 1 and 2(1). In force Jan 1, 2026 | Confirmed. Exclusions added to the explanation |

### `rules/privacy.yaml` (9 rules)

| Rule | What it says | Type of source | Name of the source | Review result |
|---|---|---|---|---|
| PIPEDA-ACCOUNTABILITY | Name a person responsible for privacy | Federal law | [Personal Information Protection and Electronic Documents Act](https://www.priv.gc.ca/en/privacy-topics/privacy-laws-in-canada/the-personal-information-protection-and-electronic-documents-act-pipeda/p_principle/) (PIPEDA), Schedule 1, Principle 1 | Not reviewed by Kawtar. Wording read on the regulator's page |
| PIPEDA-CONSENT | Tell people what their information is used for and get consent | Federal law | PIPEDA, Schedule 1, Principles 2 and 3 | Same |
| PIPEDA-SAFEGUARDS | Protect personal information | Federal law | PIPEDA, Schedule 1, Principle 7 | Same |
| PIPEDA-OPENNESS | Publish a privacy policy that covers the AI tool | Federal law | PIPEDA, Schedule 1, Principle 8 | Same |
| QC-12.1-INFORM | Tell the person when a decision is made only by automated processing | Provincial law | [Act respecting the protection of personal information in the private sector](https://www.legisquebec.gouv.qc.ca/en/document/cs/P-39.1) (Quebec, as amended by Law 25), s. 12.1 | Confirmed |
| QC-12.1-HUMAN-REVIEW | Let the person present observations to a staff member who can review the decision | Provincial law | Same act, s. 12.1 | Confirmed |
| QC-12.1-EXPLAIN | On request, explain the decision and say the information can be corrected | Provincial law | Same act, s. 12.1, second paragraph | New rule, added after the review |
| OPC-GENAI-DISCLOSE | Tell people when they are talking to a generative AI tool | Regulator guidance (not binding) | [Principles for responsible, trustworthy and privacy-protective generative AI technologies](https://www.priv.gc.ca/en/privacy-topics/technology/artificial-intelligence/gd_principles_ai/), Principle 4, Dec 7, 2023 | Confirmed |
| C36-ADM-EXPLANATION | Be ready to explain automated decisions that significantly affect a person | Federal bill (not law) | [Bill C-36](https://www.parl.ca/legisinfo/en/bill/45-1/C-36), Protecting Privacy and Consumer Data Act, s. 2, 62(2)(c), 63(4) to (6), first reading version | Confirmed. Narrowed to decisions with a significant effect |

### `rules/federal-government.yaml` (7 rules)

All seven come from the [Directive on Automated Decision-Making](https://www.tbs-sct.canada.ca/pol/doc-eng.aspx?id=32592), a Treasury Board directive under the Policy on Service and Digital. It is mandatory for the federal departments it covers, but it is not a law.

| Rule | What it says | Section | Review result |
|---|---|---|---|
| DADM-AIA | Complete, approve and publish an Algorithmic Impact Assessment before launch | 6.1.1 | Confirmed. "Approve" added |
| DADM-BIAS-TESTING | Test the data and model for bias before launch | 6.3.1 | Confirmed |
| DADM-EXPLANATION | Explain how and why the decision was made | 6.2.3, Appendix C | Confirmed |
| DADM-RECOURSE | Tell people how they can challenge the decision | 6.4.1, 6.4.1.1 | Confirmed |
| DADM-NOTICE | Give plain-language notice that an automated system is involved (every level) | 6.2.1, 6.2.2, Appendix C | **Corrected.** The rule said level 2 and up. Appendix C requires notice from level I |
| DADM-PEER-REVIEW | Independent expert review, published (level 2 and up) | 6.3.7, Appendix C | Confirmed. Section number corrected (was 6.3.6) |
| DADM-HUMAN-DECISION | A person must make the final decision (level 3 and up) | 6.3.13, Appendix C | Confirmed. Section number corrected (was 6.3.11) |

### Summary by type of source

| Type of source | Rules | Can be "not met"? |
|---|---|---|
| Federal law (PIPEDA) | 4 | Yes |
| Provincial law (Ontario, Quebec) | 4 | Yes |
| Treasury Board directive | 7 | Yes |
| Regulator guidance | 1 | No, shown as good practice |
| Federal bill | 1 | No, shown as coming |
| **Total** | **17** | |

### What the review found

| Result | Rules |
|---|---|
| Matched as written | 8 |
| Correct, wording tightened | 3 (Quebec inform, Bill C-36, AIA) |
| Wrong section number, corrected | 2 (peer review, human decision) |
| Wrong condition, corrected | 1 (notice applies from level I) |
| Too broad, narrowed | 1 (Bill C-36) |
| New rule added | 1 (QC-12.1-EXPLAIN) |

### Parts of the Directive this pack does not check
Monitoring of outcomes (6.3.2), Gender-based Analysis Plus (6.3.8), employee training (6.3.9), approval to operate (6.3.14), keeping the assessment up to date (6.1.3) and reporting (6.5). The federal pack covers the main requirements, not all of them.

## Kawtar's review checklist
Done on Nov 20, 2026, by reading the official pages.

- [x] **Ontario e-Laws, O. Reg. 476/24:** exemption wording and exclusion of internal postings confirmed (s. 1 and s. 2(1))
- [x] **Ontario ESA:** the AI disclosure is s. 8.4(1)
- [x] **LégisQuébec, P-39.1 s. 12.1:** "exclusively automated", the timing and the right to submit observations confirmed. In-force date still from secondary sources
- [x] **Directive on Automated Decision-Making:** section numbers checked. Two were wrong and are corrected (6.3.7 and 6.3.13)
- [x] **Directive, Appendix C:** peer review starts at level 2, a human makes the final decision at levels 3 and 4. Notice starts at level I, which corrected the rule
- [x] **Bill C-36:** automated decision provisions confirmed in the bill text. Stage shown on LEGISinfo
- [x] **OPC generative AI principles:** link and wording confirmed
- [ ] **PIPEDA scope:** still to confirm that the simplification is acceptable (customer information, or federally regulated business; not in QC, BC, AB)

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
