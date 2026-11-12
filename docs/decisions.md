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
