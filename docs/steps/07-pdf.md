# Step 7: PDF export

**Status:** Done, merged (PR #12) · **Model:** Fable, medium

## Goal
Download the report card as a PDF, in English or French, with the reviews and the sign-off.

## Why it matters
A report that lives only on a screen cannot be attached to a project file, sent to a manager, or kept as a record of what was checked on a given day. The PDF is the part of the app people take away.

## Tasks
- [x] Choose a PDF library: reportlab
- [x] Build the PDF from the same data as the screen
- [x] Layout: summary, impact level, counts, review status, findings by group, evidence, sources
- [x] Reviews, sign-off and rule-change alert included
- [x] Human rights questions, coverage note, "not legal advice", page numbers
- [x] Download button under every report, in the language on screen
- [x] Each download written in the audit log
- [x] Tests: 5 new ones, 121 in total
- [x] Kawtar downloads a report in both languages (on the live app, Nov 30, 2026)

## Before, now, result
- **Before:** the report existed only in the app.
- **Now:** one button gives a PDF that says exactly what the screen says.
- **Result:** a dated record that can be filed, sent or printed.

## Why the PDF cannot disagree with the screen
Step 5 split the report in two: `report.py` builds the content, `report_view.py` draws it. The PDF is a second way of drawing the same content.

```
                      +--> report_view.py  --> the screen
report.build_report --|
                      +--> export_pdf.py   --> the PDF
```

If a rule's wording or a result changes, both change together, because neither one holds its own copy.

## What the PDF contains
| Part | Content |
|---|---|
| Top | Tool name, date, description, summary sentence, impact level, coloured counts |
| Review status | "Signed off by ... on ..." or "Reviewed: 2 of 4. Not signed off yet." |
| Alert | Any rule that changed since the last check |
| Findings | One box per rule: result, rule, review, explanation, fix, evidence, source |
| Rules that do not apply | One line each, with the reason |
| End | Human rights questions, what was not checked, "not legal advice" |
| Every page | Footer with the tool name and the page number |

## How the file works: `app/export_pdf.py`
- `build_pdf(system, lang)` returns the PDF as bytes, ready for the download button.
- Each finding is kept together on a page when it fits, so a box is not cut in half.
- Text typed by people (comments, names) is escaped, so a character like `<` or `&` cannot break the file. A test checks this.

## Why reportlab
- Plain Python: it installs with `pip` on Windows and on Streamlit Cloud, with nothing else to set up.
- Its built-in fonts cover French accents, so no font files are needed.
- Honest limit: its built-in fonts do not cover every symbol. The PDF avoids arrows and special signs for that reason.

## Responsible AI choices in this step
- **A record:** the PDF carries the date, the sources, the date each rule was checked, and who reviewed.
- **Not signed is visible:** an unsigned report says so at the top.
- **The limits travel with the report:** the coverage note and "not legal advice" are in the PDF too.
- **Traceable:** each download is logged.

## Easy to confuse
- **`report.py` vs `export_pdf.py`:** the first decides what the report says. The second prints it.
- **Downloaded vs signed off:** anyone can download at any time. A download does not mean the report was approved.

## What you learn
- Why separating content from presentation pays off: the second output took one file.
- Escaping user text before putting it in a document.

## How to try it on your laptop
```
git pull
del data\registry.json
pip install -r requirements.txt
pytest
streamlit run app/main.py
```
`pip install` is needed this time: it adds reportlab. Then run LoanQuick to the end, scroll to the bottom of the report, and click "Download the report (PDF)". Switch to FR and download again.

## Done when
The report downloads as a readable PDF in both languages, with the reviews and the sign-off.
