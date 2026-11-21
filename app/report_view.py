"""Draw the report card on screen. The content comes from report.py."""

import streamlit as st

from app import report
from app.i18n import t

# Traffic-light colours. Red only for a real failure of a binding rule.
COLOUR = {
    "not_met": "red", "partly_met": "orange", "unable": "violet",
    "coming": "blue", "suggested": "blue",
    "met": "green", "ready": "green", "not_applicable": "gray",
}


def pill(status, label):
    """A small coloured label, for example a red "Not met"."""
    return f":{COLOUR[status]}-background[**{label}**]"


def _details(card, lang):
    """The evidence and the source behind one card."""
    if card["evidence"]:
        st.markdown(f'**{t("report_evidence", lang)}**')
        for item in card["evidence"]:
            line = f'- {item["label"]}: **{item["value"]}** · {item["source"]}'
            if item["quote"]:
                line += f' · "{item["quote"]}"'
            st.markdown(line)
    if card["confidence_label"]:
        st.caption(card["confidence_label"])
    source = card["source"]
    st.markdown(f'**{t("source", lang)}:** [{source["name"]}]({source["url"]}), {source["citation"]}')
    st.caption(f'{source["verification"]} · {t("checked_on", lang)} {source["checked_on"]}')


def _card(card, lang, fold_details=True):
    with st.container(border=True):
        st.markdown(f'{pill(card["status"], card["status_label"])} &nbsp; **{card["title"]}**')
        st.caption(card["binding_label"])
        st.write(card["explain"])

        if card["fix"]:
            st.markdown(f'**{t("fix", lang)}:** {card["fix"]}')

        if card["missing"]:
            st.markdown(f'**{t("report_to_settle", lang)}**')
            for item in card["missing"]:
                line = f'- {item["question"]}'
                if item["why"]:
                    line += f' *({item["why"]})*'
                st.markdown(line)

        if card["ruled_out"]:
            st.markdown(f'**{t("report_why_na", lang)}** ' + "; ".join(card["ruled_out"]))

        # Streamlit cannot put a fold inside a fold, so cards in the folded
        # "not applicable" section show a short source line instead.
        if fold_details:
            with st.expander(t("report_details", lang)):
                _details(card, lang)
        else:
            st.caption(f'{card["source"]["name"]}, {card["source"]["citation"]}')


def render(system, lang, key):
    """Show the report card for one system. Returns the report so the caller can log it."""
    data = report.build_report(system, lang)

    st.write(data["summary"])

    columns = st.columns(len(data["counts"]) + 1)
    columns[0].markdown(f'**{t("impact_level", lang)}**', help=data["impact"]["note"])
    columns[0].markdown(f'### {data["impact"]["text"]}')
    for column, count in zip(columns[1:], data["counts"]):
        column.markdown(pill(count["status"], count["label"]))
        column.markdown(f'### {count["n"]}')

    if data["settled"]:
        st.caption(f'{t("results_changed", lang)} {data["settled"]} {t("results_changed_unit", lang)}')

    for group in data["groups"]:
        if group["key"] == "not_applicable":
            with st.expander(f'{group["title"]} ({len(group["cards"])})'):
                for card in group["cards"]:
                    _card(card, lang, fold_details=False)
        else:
            st.subheader(group["title"])
            for card in group["cards"]:
                _card(card, lang)

    if data["review_questions"]:
        st.subheader(t("review_questions", lang))
        st.caption(t("report_review_note", lang))
        for question in data["review_questions"]:
            st.markdown(f"- {question}")

    if data["not_checked"]:
        st.subheader(t("not_checked", lang))
        st.caption(t("report_coverage_note", lang))
        for name in data["not_checked"]:
            st.markdown(f"- {name}")

    st.info(data["disclaimer"])
    return data
