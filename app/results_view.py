"""A simple list of results for one system. The full report card comes in step 5."""

import streamlit as st

from app import checker
from app.i18n import t

# The order results are shown in: what needs attention first.
ORDER = ["not_met", "partly_met", "unable", "coming", "suggested", "met", "ready", "not_applicable"]


def render(system, lang, key):
    """Run the check and show the results. Returns the check so the caller can log it."""
    check = checker.run_check(system)

    # The count at the top: one small number per kind of result.
    shown = [s for s in ORDER if s in check["counts"]]
    for column, status in zip(st.columns(len(shown)), shown):
        column.metric(t(f"status_{status}", lang), check["counts"][status])

    changed = checker.changes_from_answers(system)
    if changed:
        st.caption(f'{t("results_changed", lang)} {len(changed)} {t("results_changed_unit", lang)}')

    show_all = st.checkbox(t("show_not_applicable", lang), key=f"{key}_show_na")
    rows = []
    for finding in sorted(check["findings"], key=lambda f: ORDER.index(f["status"])):
        if finding["status"] == "not_applicable" and not show_all:
            continue
        rule = finding["rule"]
        result = t(f'status_{finding["status"]}', lang)
        if finding["missing"]:
            needed = ", ".join(t(f"field_{fact}", lang) for fact in finding["missing"])
            result += f' ({t("results_missing", lang)}: {needed})'
        rows.append({t("results_rule", lang): rule["title"][lang], t("results_result", lang): result,
                     t("results_weight", lang): t(f'binding_{rule["binding"]}', lang)})
    st.table(rows)

    not_checked = check["coverage"]["not_checked"]
    if not_checked:
        st.markdown(f'**{t("not_checked", lang)}**')
        for item in not_checked:
            st.markdown(f'- {item["name"][lang]}')
    st.caption(t("results_note", lang))
    return check
