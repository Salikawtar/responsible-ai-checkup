"""The app's screen. Run it with:  streamlit run app/main.py"""

import sys
from pathlib import Path

# Let Python find the "app" folder when Streamlit runs this file.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

from app import audit, impact, intake_screen, model, registry, report_view, review, rules
from app.i18n import LANGUAGES, t

st.set_page_config(page_title="Responsible AI Check-up", page_icon="✅", layout="wide")

# Less empty space at the top and a smaller title, so the first screen fits without scrolling.
st.markdown(
    """<style>
    .block-container {padding-top: 1.2rem; padding-bottom: 1rem;}
    h1 {font-size: 2rem !important; padding-bottom: 0 !important;}
    </style>""",
    unsafe_allow_html=True,
)

# ---- Logo and short presentation -------------------------------------------
ASSETS = Path(__file__).resolve().parent / "assets"
st.logo(str(ASSETS / "logo_wide.svg"), size="large", icon_image=str(ASSETS / "logo.svg"))

# ---- Language switch -------------------------------------------------------
lang = st.sidebar.radio("Language / Langue", LANGUAGES, format_func=lambda x: x.upper(), horizontal=True)
st.sidebar.caption(t("about_short", lang))
st.sidebar.markdown(f'[{t("about_video", lang)}](https://youtu.be/urkn6mAt-IY) · [GitHub](https://github.com/Salikawtar/responsible-ai-checkup)')

# ---- Demo: "what if a rule changed?" ----------------------------------------
# Changes one rule in memory only, to show the "a rule changed" alert.
st.sidebar.divider()
st.sidebar.caption(t("sim_title", lang))
rules.set_simulation("c36_law" if st.sidebar.toggle(t("sim_c36", lang), key="sim_c36") else None)
if rules.active_simulation():
    st.sidebar.info(t("sim_on", lang))

# Whether the AI model can read any description, or only the examples.
st.sidebar.divider()
st.sidebar.caption(t("mode_model" if model.has_key() else "mode_demo", lang))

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


tab_new, tab_systems, tab_rules, tab_audit = st.tabs(
    [t("tab_new", lang), t("tab_systems", lang), t("tab_rules", lang), t("tab_audit", lang)]
)

# ---- New check-up tab ------------------------------------------------------
with tab_new:
    intake_screen.render(lang, systems)

# ---- Systems tab -----------------------------------------------------------
with tab_systems:
    # Systems whose last check is out of date because a rule changed since.
    outdated = [s["name"] for s in systems if review.rule_changes(s)]
    if outdated:
        st.warning(f'**{t("alert_systems", lang)}:** {", ".join(outdated)}')

    names = {s["id"]: s["name"] for s in systems}
    chosen = st.selectbox(t("pick_system", lang), list(names), format_func=names.get)
    system = registry.get_system(systems, chosen)

    st.write(system["description"][lang])

    missing = registry.unknown_facts(system)
    result = impact.estimate(system)
    if result["level"] is None:
        impact_text = t("impact_unknown", lang)
    elif system.get("org_type") == "federal_government":
        impact_text = f'{t("level", lang)} {result["label"]}'
    else:
        impact_text = t(f'impact_{result["label"]}', lang)

    left, right = st.columns(2)
    left.metric(t("unknown_count", lang), len(missing))
    right.metric(t("impact_level", lang), impact_text, help=t("impact_note", lang))

    # Facts are shown in three groups so the list stays readable.
    st.subheader(t("facts", lang))
    for group, fields in registry.GROUPS.items():
        with st.expander(t(f"group_{group}", lang), expanded=(group == "about")):
            rows = [{t("field", lang): t(f"field_{f}", lang), "": show_value(system.get(f))} for f in fields]
            st.table(rows)

    # The report card for this system, with the reviewer's controls.
    if st.toggle(t("run_check", lang), key=f"report_{chosen}"):
        if not system.get("last_check"):
            # Remember what the rules look like now, so a later rule change can be noticed.
            if st.button(t("record_check", lang), key=f"record_{chosen}", help=t("record_check_help", lang)):
                review.take_snapshot(system)
                registry.save_registry(systems)
                audit.log_action("system", "check_recorded", chosen, {})
                st.rerun()
        report_view.render(system, lang, key=f"systems_{chosen}", systems=systems)

    # Changing a fact: the change is saved AND written to the audit log.
    with st.expander(t("edit_fact", lang)):
        with st.form("edit"):
            field = st.selectbox(t("field", lang), list(registry.FIELDS), format_func=lambda f: t(f"field_{f}", lang))
            raw = st.text_input(t("new_value", lang), help="yes / no / a number / text, or leave empty for unknown")
            if field in registry.CHOICES:
                st.caption(" / ".join(registry.CHOICES[field]))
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

# ---- Rule packs tab --------------------------------------------------------
with tab_rules:
    st.caption(t("rules_note", lang))
    for pack in rules.load_packs():
        st.subheader(pack["name"][lang])
        st.write(pack["summary"][lang])
        for rule in pack["rules"]:
            label = t(f'binding_{rule["binding"]}', lang)
            with st.expander(f'{rule["title"][lang]}  ·  {label}'):
                st.write(rule["explain"][lang])
                st.markdown(f'**{t("fix", lang)}:** {rule["fix"][lang]}')
                st.markdown(f'**{t("source", lang)}:** [{rule["source"]["name"]}]({rule["source"]["url"]}), {rule["source"]["citation"]}')
                st.caption(f'{t("verified_" + rule["verification"]["level"], lang)} · {t("checked_on", lang)} {pack["checked_on"]}')

    st.subheader(t("review_questions", lang))
    for question in rules.load_review_questions()["questions"]:
        st.markdown(f"- {question[lang]}")

    st.subheader(t("coming_next", lang))
    for item in rules.load_coming_next():
        st.markdown(f'- {item["name"][lang]}')

# ---- Audit log tab ---------------------------------------------------------
with tab_audit:
    st.caption(t("audit_note", lang))
    log = audit.read_log()
    if not log:
        st.info(t("audit_empty", lang))
    else:
        st.dataframe(list(reversed(log)), width="stretch")
