"""PDF export: print the report card as a document to keep, attach or send.

The PDF is built from the same data as the screen (report.build_report), so
the two can never say different things. It includes the reviewer's decisions
and the sign-off.

Library: reportlab. It is plain Python, so it installs the same way on a
laptop and on Streamlit Cloud.
"""

from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app import report
from app.i18n import t

# The same traffic-light meaning as on screen: (background, text).
PALETTE = {
    "not_met": ("#FBE3E3", "#9B1C1C"), "partly_met": ("#FDEBD3", "#8A4B08"),
    "unable": ("#ECE9FB", "#4C3FA8"), "coming": ("#E1EEFB", "#0F4C81"), "suggested": ("#E1EEFB", "#0F4C81"),
    "met": ("#E2F3E4", "#1E6B2A"), "ready": ("#E2F3E4", "#1E6B2A"),
    "not_applicable": ("#EEEEEC", "#55554F"), "set_aside": ("#EEEEEC", "#55554F"),
}
INK, MUTED, LINE = colors.HexColor("#14212B"), colors.HexColor("#56656F"), colors.HexColor("#D7DEE3")


def _styles():
    base = dict(fontName="Helvetica", textColor=INK, alignment=TA_LEFT)
    return {
        "title": ParagraphStyle("title", **{**base, "fontName": "Helvetica-Bold"}, fontSize=20, leading=24, spaceAfter=2),
        "sub": ParagraphStyle("sub", **{**base, "textColor": MUTED}, fontSize=10, leading=13, spaceAfter=8),
        "h2": ParagraphStyle("h2", **{**base, "fontName": "Helvetica-Bold"}, fontSize=13, leading=16, spaceBefore=12, spaceAfter=6),
        "body": ParagraphStyle("body", **base, fontSize=9.5, leading=13, spaceAfter=3),
        "small": ParagraphStyle("small", **{**base, "textColor": MUTED}, fontSize=8, leading=10.5, spaceAfter=2),
        "card_title": ParagraphStyle("card_title", **{**base, "fontName": "Helvetica-Bold"}, fontSize=10.5, leading=13.5),
        "cell": ParagraphStyle("cell", **{**base, "fontName": "Helvetica-Bold"}, fontSize=8.5, leading=10.5),
    }


def _p(text, style):
    return Paragraph(escape(str(text)), style)


def _pill(status, label, style):
    """A coloured label, as a one-cell table (reportlab has no rounded tags)."""
    background, ink = PALETTE[status]
    cell = Paragraph(f'<font color="{ink}">{escape(label)}</font>', style)
    table = Table([[cell]], colWidths=[1.45 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(background)),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return table


def _card(card, lang, st):
    """One finding: result, rule, explanation, what to do, evidence, source, review."""
    head = Table([[_pill(card["status"], card["status_label"], st["cell"]), _p(card["title"], st["card_title"])]],
                 colWidths=[1.55 * inch, 5.15 * inch])
    head.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                              ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    parts = [head, _p(card["binding_label"], st["small"])]

    made = card["review"]
    if made:
        line = f'{made["decision_label"]} {t("review_by", lang)} {made["who"]} {t("review_on", lang)} {made["when"][:10]}'
        if made["decision"] != "accept":
            line += f'. {t("review_was", lang)}: {card["checker_status_label"]}'
        if made["comment"]:
            line += f'. "{made["comment"]}"'
        parts.append(Paragraph(f"<b>{escape(line)}</b>", st["body"]))
    elif card["review_stale"]:
        parts.append(_p(t("review_stale", lang), st["small"]))

    parts.append(_p(card["explain"], st["body"]))
    if card["fix"]:
        parts.append(Paragraph(f'<b>{escape(t("fix", lang))}:</b> {escape(card["fix"])}', st["body"]))
    if card["missing"]:
        parts.append(Paragraph(f'<b>{escape(t("report_to_settle", lang))}</b>', st["body"]))
        for item in card["missing"]:
            why = f' ({item["why"]})' if item["why"] else ""
            parts.append(_p(f'- {item["question"]}{why}', st["body"]))
    if card["ruled_out"]:
        parts.append(_p(f'{t("report_why_na", lang)} {"; ".join(card["ruled_out"])}', st["body"]))

    if card["evidence"]:
        facts = "; ".join(
            f'{item["label"]}: {item["value"]} ({item["source"]}' + (f', "{item["quote"]}"' if item["quote"] else "") + ")"
            for item in card["evidence"])
        parts.append(_p(f'{t("report_evidence", lang)}: {facts}', st["small"]))
    if card["confidence_label"]:
        parts.append(_p(card["confidence_label"], st["small"]))
    source = card["source"]
    parts.append(Paragraph(
        f'{escape(t("source", lang))}: <link href="{escape(source["url"])}" color="#0B6E73">{escape(source["name"])}</link>, '
        f'{escape(source["citation"])}. {escape(source["verification"])}, {escape(t("checked_on", lang))} {source["checked_on"]}.',
        st["small"]))

    box = Table([[parts]], colWidths=[6.9 * inch])
    box.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                             ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 7),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return [KeepTogether(box), Spacer(1, 6)]


def build_pdf(system, lang):
    """Return the report card for one system as PDF bytes."""
    data = report.build_report(system, lang)
    st = _styles()
    footer = f'{t("title", lang)} · {data["name"]} · {t("pdf_footer", lang)}'

    def page(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(0.75 * inch, 0.5 * inch, footer)
        canvas.drawRightString(LETTER[0] - 0.75 * inch, 0.5 * inch, f'{t("pdf_page", lang)} {doc.page}')
        canvas.restoreState()

    story = [
        _p(f'{t("report_title", lang)}: {data["name"]}', st["title"]),
        _p(f'{t("title", lang)} · {data["date"]}', st["sub"]),
    ]
    if data["description"]:
        story.append(_p(data["description"], st["body"]))
    story += [Spacer(1, 4), Paragraph(f'<b>{escape(data["summary"])}</b>', st["body"]),
              _p(f'{t("impact_level", lang)}: {data["impact"]["text"]}. {data["impact"]["note"]}', st["body"])]

    # The counts, as a row of coloured cells.
    cells = [[_pill(c["status"], f'{c["n"]}  {c["label"]}', st["cell"]) for c in data["counts"]]]
    counts = Table(cells, colWidths=[1.5 * inch] * len(data["counts"]), hAlign="LEFT")
    counts.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]))
    story += [Spacer(1, 4), counts, Spacer(1, 6)]

    # Review status: who signed, or how far the review is.
    progress = data["progress"]
    if data["signed_off"]:
        signed = data["signed_off"]
        story.append(Paragraph(f'<b>{escape(t("review_signed", lang))} {escape(signed["who"])} '
                               f'{escape(t("review_on", lang))} {signed["when"][:10]}</b>', st["body"]))
    else:
        story.append(_p(f'{t("review_progress", lang)}: {progress["done"]} {t("review_of", lang)} {progress["total"]}. '
                        f'{t("pdf_not_signed", lang)}', st["body"]))

    if data["rule_changes"]:
        story.append(Paragraph(f'<b>{escape(t("alert_title", lang))}</b>', st["body"]))
        for change in data["rule_changes"]:
            story.append(_p(f'- {change["title"]}: {change["old_binding"] or t("alert_new_rule", lang)} / '
                            f'{change["new_binding"]}. {t("alert_result", lang)}: {change["old_status"] or "-"} / {change["new_status"]}',
                            st["body"]))

    for group in data["groups"]:
        story.append(_p(f'{group["title"]} ({len(group["cards"])})', st["h2"]))
        if group["key"] == "not_applicable":
            # Kept short: one line per rule, with the reason.
            for card in group["cards"]:
                reason = f' {"; ".join(card["ruled_out"])}' if card["ruled_out"] else ""
                story.append(Paragraph(f'<b>{escape(card["title"])}.</b>{escape(reason)}', st["small"]))
        else:
            for card in group["cards"]:
                story += _card(card, lang, st)

    if data["review_questions"]:
        story += [_p(t("review_questions", lang), st["h2"]), _p(t("report_review_note", lang), st["small"])]
        story += [_p(f"- {question}", st["body"]) for question in data["review_questions"]]
    if data["not_checked"]:
        story += [_p(t("not_checked", lang), st["h2"]), _p(t("report_coverage_note", lang), st["small"])]
        story += [_p(f"- {name}", st["body"]) for name in data["not_checked"]]

    story += [Spacer(1, 10), Paragraph(f'<b>{escape(data["disclaimer"])}</b>', st["body"])]

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=LETTER, leftMargin=0.75 * inch, rightMargin=0.75 * inch,
                            topMargin=0.7 * inch, bottomMargin=0.8 * inch,
                            title=f'{t("report_title", lang)}: {data["name"]}', author=t("title", lang))
    doc.build(story, onFirstPage=page, onLaterPages=page)
    return buffer.getvalue()


def file_name(system, lang):
    """A tidy file name, for example report-loanquick-fr.pdf."""
    return f'report-{system["id"]}-{lang}.pdf'
