"""The app's screen. Run it with:  streamlit run app/main.py"""

import sys
from pathlib import Path

# Let Python find the "app" folder when Streamlit runs this file.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

from app import audit, registry
from app.i18n import LANGUAGES, t

st.set_page_config(page_title="Responsible AI Check-up", page_icon="✅", layout="wide")

# ---- Language switch -------------------------------------------------------
lang = st.sidebar.radio("Language / Langue", LANGUAGES, format_func=lambda x: x.upper(), horizontal=True)

st.title(t("title", lang))
st.caption(t("tagline", lang))

systems = registry.load_registry()


def show_value(value):
    """How a fact appears on screen: unknown facts show a clear question mark."""
    if value is None:
        return t("unknown", lang)
    if value is True:
        return t("yes", lang)
    if value is False:
        return t("no", lang)
    return str(value)


tab_systems, tab_audit = st.tabs([t("tab_systems", lang), t("tab_audit", lang)])

# ---- Systems tab -----------------------------------------------------------
with tab_systems:
    names = {s["id"]: s["name"] for s in systems}
    chosen = st.selectbox(t("pick_system", lang), list(names), format_func=names.get)
    system = registry.get_system(systems, chosen)

    st.write(system["description"][lang])

    missing = registry.unknown_facts(system)
    st.metric(t("unknown_count", lang), len(missing))

    st.subheader(t("facts", lang))
    rows = [{t("field", lang): t(f"field_{f}", lang), "": show_value(system.get(f))} for f in registry.FIELDS]
    st.table(rows)

    # Changing a fact: the change is saved AND written to the audit log.
    with st.expander(t("edit_fact", lang)):
        with st.form("edit"):
            field = st.selectbox(t("field", lang), list(registry.FIELDS), format_func=lambda f: t(f"field_{f}", lang))
            raw = st.text_input(t("new_value", lang), help="yes / no / a number / text, or leave empty for unknown")
            who = st.text_input(t("your_name", lang))
            submitted = st.form_submit_button(t("save", lang))

        if submitted:
            if not who.strip():
                st.error(t("error_name", lang))
            else:
                kind = registry.FIELDS[field]
                text = raw.strip().lower()
                try:
                    if text == "":
                        value = None
                    elif kind is bool:
                        if text not in ("yes", "no", "oui", "non"):
                            raise ValueError("yes / no")
                        value = text in ("yes", "oui")
                    elif kind is int:
                        value = int(text)
                    else:
                        value = raw.strip()
                    old = registry.update_fact(systems, chosen, field, value)
                    registry.save_registry(systems)
                    audit.log_action(who.strip(), "update_fact", chosen, {"field": field, "old": old, "new": value})
                    st.success(t("saved", lang))
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))

# ---- Audit log tab ---------------------------------------------------------
with tab_audit:
    st.caption(t("audit_note", lang))
    log = audit.read_log()
    if not log:
        st.info(t("audit_empty", lang))
    else:
        st.dataframe(list(reversed(log)), width="stretch")
