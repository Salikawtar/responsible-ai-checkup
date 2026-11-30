# Decision log

Each entry says what we decided and why. Newest at the bottom.

## D1. Audience is the AI Ladies Lounge, not ISC (Nov 2026)
- The app is for the Build Lab 2026 demo. It is also a CV and GitHub piece.
- Why: a general audience needs a general case, not an ECCC-specific one.

## D2. General AI projects, Canadian rules (Nov 2026)
- The app checks any AI project against Canadian rules, organized as rule packs.
- Why: easier for a non-technical audience to relate to, and more reusable.

## D3. Lead demo case is HireFast (Nov 2026)
- An AI that ranks job applicants. Contrast cases: AskMaple (store chatbot) and BenefitCheck (federal benefits).
- Why: everyone has applied for a job. Ontario's job posting AI disclosure rule (in force Jan 1, 2026) is a clear, recent hook.

## D4. Rules decide, the AI model only reads (Nov 2026)
- The AI model extracts facts and drafts explanations. Pass or fail comes from the rule files.
- Why: repeatable, explainable results. A responsible AI choice in itself.

## D5. Smart follow-up questions (Nov 12, 2026)
- After the description, the app asks only about missing facts that change a result. Each rule has a follow-up question field.
- Why: a description alone leaves gaps; a long form loses people.
- Cost: more build work, and the checker runs twice.

## D6. Bilingual from day one (Nov 2026)
- Every label and rule has EN and FR text.
- Why: Canadian context, and adding French later is harder.

## D7. Private repo now, public before the demo (Nov 12, 2026)
- Why: people see it once it looks finished.

## D8. Repo doubles as a learning guide (Nov 12, 2026)
- The `docs/` folder explains architecture, steps and decisions in plain words.
- Why: Kawtar wants to understand every step, and it shows process to recruiters.

## D9. Rebuild the foundation step by step (Nov 12, 2026)
- Code from an earlier session existed only in Claude's workspace. Kawtar chose to rebuild it from scratch instead of importing it.
- Why: so every piece is built in front of her and explained in the step files.

## D10. Facts can be unknown (Nov 12, 2026)
- Each fact on a system card is yes, no, a value, or unknown (`null`). Unknown is never treated as no.
- Why: treating unknown as no would make the app accuse people unfairly. Unknown facts become follow-up questions in step 3.

## D11. Three rule packs done well for the demo (Nov 12, 2026)
- Build three packs in depth: privacy (PIPEDA, Quebec Law 25 automated decisions), Ontario hiring (ESA job posting AI disclosure), federal government (Policy on Service and Digital, Directive on Automated Decision-Making, Algorithmic Impact Assessment).
- Other packs (other provinces, health, finance, marketing claims) show as "coming next".
- Why: one wrong legal claim in a demo hurts more than a missing pack.
- Packs are organized by law, not by business, so a new business reuses them automatically. A new law or sector means a new pack, never a rebuild.

## D12. Every rule is labelled by how binding it is (Nov 12, 2026)
- Law in force: can be "not met". Voluntary code or guidance: "good practice". Proposed bill (C-36, C-34): "coming", never "not met".
- Why: this distinction is what makes the app credible to governance people.

## D13. Impact level inspired by the AIA (Nov 12, 2026)
- Federal tools get an estimated AIA level (I to IV) from a short set of key questions. Other tools get low, medium or high, marked "inspired by the AIA".
- Honest limit: the official AIA has 100+ questions, so ours is an estimate. The report says so and points federal teams to the official AIA tool.
- Why: a recognized Canadian scale gives the report card a clear risk level at the top.

## D14. Human rights shown as risks to review, not pass/fail (Nov 12, 2026)
- Discrimination can't be judged from a description, so the app asks review questions (for example "Has the tool been tested for bias?") instead of giving met / not met.

## D15. Coverage note on every report (Nov 12, 2026)
- Each report says what was checked and what was not, for example "Checked: privacy, Ontario hiring. Not checked: health rules."
- Why: a business we have no pack for gets an honest "not checked", never a false "all clear".

## D16. A fourth binding label: mandatory policy (Nov 12, 2026)
- The Directive on Automated Decision-Making is not a statute, but federal departments must follow it. Calling it "law" would be inaccurate, and "good practice" would be too weak.
- So rules have four labels: law, mandatory_policy, good_practice, proposed. Only the first two can be "not met".

## D17. Every rule says how well it was checked (Nov 12, 2026)
- Each rule has `verification.level`: official (read on a government or regulator page) or secondary (from summaries, to confirm).
- Why: some official pages could not be opened while building. Showing this is more honest than pretending everything was verified. Kawtar's review turns secondary into official.

## D18. Question wording lives in one file (Nov 12, 2026)
- `rules/questions.yaml` holds one question per fact. Each rule only says why it needs the fact.
- Why: several rules need the same fact, and the user should be asked once, with the same words.
- This refines D5, which put the question text inside each rule.

## D19. PIPEDA scope is modelled simply (Nov 12, 2026)
- PIPEDA rules apply when a private business handles customer or public information, or is federally regulated, outside QC, BC and AB.
- Consequence: PIPEDA is "not applicable" to HireFast's job applicants (provincially regulated employer in Ontario).
- Honest limit: real scope questions (cross-border flows, exemption orders) are more detailed than this.
- Accepted by Kawtar on Nov 30, 2026. The README lists it as a known limit.

## D20. Rules reviewed against the official texts (Nov 20, 2026)
- Kawtar read the official pages for 12 rules and compared them with the rule files.
- Found and fixed: federal notice applies from impact level I (the rule said level 2), two wrong section numbers in the Directive (peer review is 6.3.7, human involvement is 6.3.13), and Bill C-36 narrowed to decisions with a legal or similarly significant effect.
- Added a third Quebec rule, QC-12.1-EXPLAIN, for the duty to explain an automated decision on request. 17 rules in total.
- Why it matters: without the review, the app would have told a level I federal tool that notice did not apply to it.

## D21. Keep the one proposed rule (Nov 20, 2026)
- Bill C-36 is not law, so its rule has no legal weight. It stays because it shows the "proposed" label and feeds the "rule changed" alert, and it can never count against a tool.

## D22. A fixed workflow, not an agent (Nov 20, 2026)
- The AI model does two jobs only: read the description (step 3) and draft explanations (later). The steps are fixed and the rules decide.
- Why: a compliance tool must give the same answer for the same facts and be able to explain it.
- Honest limit: the project does not carry the word "agent". An agent element (the model choosing follow-up questions) was considered and left out.

## D23. A count at the top of the report, not an overall score (Nov 20, 2026)
- The report shows results rule by rule, with a simple count (met, not met, can't tell).
- Why: a single score hides what matters. A tool could score 90% and still break the one law that applies to it.

## D24. OpenRouter for the model, plus a demo mode (Nov 20, 2026)
- The app calls a model through OpenRouter, with the key in `.env`. The model is one setting (`CHECKUP_MODEL`), a small one by default.
- Without a key, the three example descriptions use saved answers.
- Why: one key gives access to many models, and demo mode is a safety net if the key or the internet fails during the demo.

## D25. Questions are asked in two rounds (Nov 20, 2026)
- Round 1 asks what decides whether a rule applies. Round 2 asks what the applicable rules require.
- Why: nobody is asked whether they did something a rule requires before we know the rule is about them.

## D26. How a "no" is shown depends on the rule's weight (Nov 21, 2026)
- Law or mandatory policy: not met. Good practice: suggested. Proposed bill: coming, get ready (and "ready for it" when already done).
- Why: the same missing safeguard can be a legal failure, a recommendation, or something to prepare for. Showing them the same way would mislead.

## D27. LoanQuick is a fourth example (Nov 21, 2026)
- A Quebec credit union tool that approves or refuses loans automatically. It came from Kawtar's first test with a real model.
- Why: it gives 1 met, 2 not met and 1 coming, which shows more of the report than HireFast alone, and it shows Quebec's rules.
- The first test also showed a gap: Quebec's general privacy duties are not checked. The not-checked list now says so.

## D28. No AI writes the report (Nov 21, 2026)
- Explanations come from the rule files and the summary from a template. This changes D22, which planned for the model to draft explanations.
- Why: the same check gives the same report, word for word, and nothing in it can be invented.
- Honest limit: the wording is not tailored to each tool.
- The AI model now has one job in the whole app: reading the description.

## D29. Report content is built separately from the screen (Nov 21, 2026)
- `report.py` builds the content as plain data. `report_view.py` draws it. The PDF in step 7 will reuse the same content.
- Why: the screen and the PDF can never disagree, and the content can be tested without a screen.

## D30. Three reviewer decisions, and limits on the reviewer (Nov 21, 2026)
- Accept, change, set aside. Changing or setting aside needs a comment. The checker's original result is always kept.
- A reviewer can only pick results that fit the rule's weight: a bill or a good practice cannot be marked "not met".
- Why: the person has the last word, but every override must be explainable, and the difference between a law and a bill must hold even against a person.

## D31. Reviews and sign-offs expire (Nov 21, 2026)
- A review stops counting when the result or the rule changes after it was made. A sign-off holds only while every review behind it is valid.
- Why: a signature on an out-of-date finding is worse than no signature.

## D32. A "what if" switch for the rule-changed alert (Nov 21, 2026)
- The sidebar can treat Bill C-36 as law, in memory only, to show the alert.
- Why: the alert cannot be shown otherwise without editing rule files in front of an audience.
- Honest limit: the switch is shared by all users of the running app. It is a demo aid, not a feature for real use.

## D33. reportlab for the PDF (Nov 21, 2026)
- The PDF is built with reportlab from the same data as the screen.
- Why: plain Python, so it installs the same way on a laptop and on Streamlit Cloud, and its built-in fonts cover French accents.
- Honest limit: built-in fonts do not cover every symbol, so the PDF avoids arrows and special signs.

## D34. Streamlit Cloud, with the key in Streamlit secrets (Nov 30, 2026)
- The app goes online on Streamlit Cloud. The key is pasted in the app's Secrets box, never in the repo. `read_setting` looks in the environment, then Streamlit secrets, then `.env`.
- The online app uses its own OpenRouter key with a low spending limit, separate from Kawtar's personal key.
- Library versions are fixed in `requirements.txt` so the online app installs what was tested.
- Why: free hosting made for Streamlit apps, and a public link judges can open without installing anything.
- Honest limit: files written online (registry, audit log) are wiped when the app restarts. The README says so, and the PDF is the record to keep.

## D35. The input screens fit on one screen (Nov 30, 2026)
- The "API key is set" notice moved from the middle of the screen to the sidebar. Less space at the top, a smaller title, examples on one line.
- Confirm screen: facts in four columns, the quote behind each fact in the (?) tooltip, the buttons next to the title. Questions: two columns, "why we ask" in the (?) tooltip.
- Why: the demo audience should see the whole step at once, without scrolling.
- Honest limit: the quotes and the "why we ask" text are one hover away instead of always visible. The report card still scrolls: it is a full report.

## D36. The report card keeps scrolling (Nov 30, 2026)
- The input screens fit on one screen (D35), but the report card stays a full page that scrolls.
- Why: it is the full report, the moment of the demo where everything is shown. Folding every finding behind a click would add clicks while presenting and rework the review controls days before the demo.
- Honest limit: on a laptop screen the report card is 2 to 4 screens long.

## D37. Logo and short presentation in the sidebar (Nov 30, 2026)
- An original logo (red shield with a check mark) at the top of the sidebar, a two-line presentation in EN and FR, and links to the demo video and GitHub.
- Why: a visitor who opens the link without the demo should understand the app in a few seconds.
- Honest limit: Streamlit keeps the logo small. The Bill C-36 switch stays visible without scrolling.
