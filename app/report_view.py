"""Draw the report card on screen, with the reviewer's controls.

The content comes from report.py. The reviewer's decisions are saved by review.py
and every one of them is written in the audit log.
"""

import streamlit as st

from app import audit, export_pdf, registry, report, review
from app.i18n import t

# Traffic-light colours. Red only for a real failure of a binding rule.
COLOUR = {
    "not_met": "red", "partly_met": "orange", "unable": "violet",
    "coming": "blue", "suggested": "blue",
    "met": "green", "ready": "green",
    "not_applicable": "gray", "set_aside": "gray",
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


def _review_form(card, system, systems, lang, key):
    """The reviewer's controls for one finding: accept, change or set aside, with a comment."""
    with st.expander(t("review_title", lang)):
        with st.form(f"{key}_review_{card['id']}"):
            decision = st.radio(t("review_decision", lang), review.DECISIONS,
                                format_func=lambda d: t(f"review_{d}", lang), key=f"{key}_dec_{card['id']}")
            new_status = st.selectbox(t("review_new_result", lang), card["allowed_results"],
                                      format_func=lambda s: t(f"status_{s}", lang), key=f"{key}_new_{card['id']}")
            comment = st.text_area(t("review_comment", lang), help=t("review_comment_help", lang),
                                   key=f"{key}_com_{card['id']}", height=80)
            saved = st.form_submit_button(t("review_save", lang))

        if saved:
            who = st.session_state.get(f"{key}_reviewer", "")
            try:
                made = review.record(system, card["id"], who, decision, comment,
                                     new_status if decision == "change" else None)
            except ValueError as error:
                st.error(t(f"err_{error}", lang))
            else:
                registry.save_registry(systems)
                audit.log_action(made["who"], f"review_{decision}", system["id"], {
                    "rule": card["id"], "checker_result": made["status_at_review"],
                    "new_result": made["new_status"], "comment": made["comment"],
                })
                st.rerun()


def _card(card, lang, system=None, systems=None, key="", in_fold=False):
    with st.container(border=True):
        st.markdown(f'{pill(card["status"], card["status_label"])} &nbsp; **{card["title"]}**')
        st.caption(card["binding_label"])

        made = card["review"]
        if made:
            line = f'**{made["decision_label"]}** {t("review_by", lang)} {made["who"]} {t("review_on", lang)} {made["when"][:10]}'
            if made["decision"] != "accept":
                line += f' · {t("review_was", lang)}: {card["checker_status_label"]}'
            if made["comment"]:
                line += f' · "{made["comment"]}"'
            st.success(line)
        elif card["review_stale"]:
            st.warning(t("review_stale", lang))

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
        if in_fold:
            st.caption(f'{card["source"]["name"]}, {card["source"]["citation"]}')
            return
        with st.expander(t("report_details", lang)):
            _details(card, lang)
        if systems is not None:
            _review_form(card, system, systems, lang, key)


def _rule_change_alert(data, system, systems, lang, key):
    """Tell the user when a rule changed after this system was checked."""
    st.warning(f'**{t("alert_title", lang)}** ({t("alert_last", lang)}: {data["last_check"][:10]})')
    for change in data["rule_changes"]:
        if change["kind"] == "new":
            st.markdown(f'- **{change["title"]}** · {t("alert_new_rule", lang)} · {t("alert_result", lang)}: {change["new_status"]}')
        else:
            st.markdown(
                f'- **{change["title"]}** · {t("alert_was", lang)} *{change["old_binding"]}*, '
                f'{t("alert_now", lang)} *{change["new_binding"]}* · {t("alert_result", lang)}: '
                f'{change["old_status"]} → {change["new_status"]}'
            )
    if systems is not None and st.button(t("alert_recheck", lang), key=f"{key}_recheck"):
        review.take_snapshot(system)
        registry.save_registry(systems)
        audit.log_action(st.session_state.get(f"{key}_reviewer") or "system", "recheck_after_rule_change", system["id"],
                         {"rules": [c["title"] for c in data["rule_changes"]]})
        st.rerun()


def render(system, lang, key, systems=None):
    """Show the report card for one system.

    When `systems` is given, the reviewer's controls are shown and decisions are saved.
    Returns the report data so the caller can log the check.
    """
    data = report.build_report(system, lang)

    if data["rule_changes"]:
        _rule_change_alert(data, system, systems, lang, key)

    st.write(data["summary"])

    columns = st.columns(len(data["counts"]) + 1)
    columns[0].markdown(f'**{t("impact_level", lang)}**', help=data["impact"]["note"])
    columns[0].markdown(f'### {data["impact"]["text"]}')
    for column, count in zip(columns[1:], data["counts"]):
        column.markdown(pill(count["status"], count["label"]))
        column.markdown(f'### {count["n"]}')

    if data["settled"]:
        st.caption(f'{t("results_changed", lang)} {data["settled"]} {t("results_changed_unit", lang)}')

    # The reviewer: who is reviewing, how far along, and the sign-off.
    if systems is not None:
        with st.container(border=True):
            left, right = st.columns([2, 3])
            left.text_input(t("review_name", lang), key=f"{key}_reviewer", help=t("review_name_help", lang))
            progress = data["progress"]
            right.markdown(f'**{t("review_progress", lang)}: {progress["done"]} {t("review_of", lang)} {progress["total"]}**')
            right.progress(progress["done"] / progress["total"] if progress["total"] else 1.0)
            if data["signed_off"]:
                signed = data["signed_off"]
                right.success(f'{t("review_signed", lang)} {signed["who"]} {t("review_on", lang)} {signed["when"][:10]}')
            elif progress["done"] < progress["total"]:
                right.caption(t("review_need_all", lang))
            elif right.button(t("review_signoff", lang), key=f"{key}_signoff", type="primary"):
                try:
                    signed = review.sign_off(system, st.session_state.get(f"{key}_reviewer", ""))
                except ValueError as error:
                    st.error(t(f"err_{error}", lang))
                else:
                    registry.save_registry(systems)
                    audit.log_action(signed["who"], "sign_off", system["id"], {"findings_reviewed": progress["total"]})
                    st.rerun()

    for group in data["groups"]:
        if group["key"] == "not_applicable":
            with st.expander(f'{group["title"]} ({len(group["cards"])})'):
                for card in group["cards"]:
                    _card(card, lang, in_fold=True)
        else:
            st.subheader(group["title"])
            for card in group["cards"]:
                _card(card, lang, system, systems, key)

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

    # The same report as a PDF. Each download is written in the audit log.
    st.download_button(
        t("pdf_download", lang), data=export_pdf.build_pdf(system, lang),
        file_name=export_pdf.file_name(system, lang), mime="application/pdf",
        key=f"{key}_pdf", help=t("pdf_help", lang),
        on_click=audit.log_action,
        args=(st.session_state.get(f"{key}_reviewer") or "user", "pdf_downloaded", system["id"], {"language": lang}),
    )
    return data
