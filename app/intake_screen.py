"""The "New check-up" screen: describe, confirm, answer, summary.

The screen follows four fixed stages. It is not an agent: the AI model is used
once, to read the description. Everything after that is ordinary code.

    1. describe   the user types a paragraph (or picks an example)
    2. confirm    the app shows the facts it understood, and the user corrects them
    3. questions  the app asks only what is still needed (round 1, then round 2)
    4. done       the system is saved, logged, and summarized

Streamlit re-runs this file from the top on every click, so the stage and the
draft answers are kept in st.session_state between clicks.
"""

import streamlit as st

from app import audit, followup, impact, model, registry, report_view, review
from app.i18n import t

STAGES = ["describe", "confirm", "questions", "done"]


def _reset():
    for key in list(st.session_state):
        if key.startswith("intake_") or key.startswith("fact_") or key.startswith("q_"):
            del st.session_state[key]
    st.session_state.intake_stage = "describe"


def _draft_system():
    """The system being built, as a card with every fact (unknown ones are None)."""
    facts = st.session_state.intake_facts
    return {"org_type": None, **{f: facts.get(f) for f in registry.FIELDS}}


def fact_input(fact, value, key, lang, label=None, help=None):
    """Show the right kind of control for a fact and return the chosen value (None = unknown)."""
    kind = registry.FIELDS[fact]
    label = label or t(f"field_{fact}", lang)
    unknown = t("choose", lang)
    if kind is bool:
        options = [None, True, False]
        names = {None: unknown, True: t("yes", lang), False: t("no", lang)}
        return st.selectbox(label, options, index=options.index(value), format_func=names.get, key=key, help=help)
    if fact in registry.CHOICES:
        options = [None] + registry.CHOICES[fact]
        return st.selectbox(label, options, index=options.index(value) if value in options else 0,
                            format_func=lambda v: unknown if v is None else v, key=key, help=help)
    text = st.text_input(label, value="" if value is None else str(value), key=key, help=help).strip()
    if text == "":
        return None
    if kind is int:
        if not text.isdigit():
            st.error(t("err_number", lang))
            return "invalid"
        return int(text)
    return text.upper() if fact == "province" else text.lower() if fact == "sector" else text


def render(lang, systems):
    if "intake_stage" not in st.session_state:
        _reset()
    stage = st.session_state.intake_stage

    # A simple progress line: the current stage is in bold.
    labels = [t(f"step_{s}", lang) for s in STAGES]
    st.markdown("  →  ".join(f"**{label}**" if s == stage else label for s, label in zip(STAGES, labels)))

    # ---- 1. Describe -------------------------------------------------------
    if stage == "describe":
        st.write(t("new_intro", lang))

        # The examples sit on one line, with their label in front, to keep the screen short.
        # (Whether an API key is set is shown in the sidebar, not here: users do not need it.)
        examples = model.load_demo()
        columns = st.columns([1.2] + [1] * len(examples), vertical_alignment="center")
        columns[0].caption(t("examples", lang))
        for column, example in zip(columns[1:], examples):
            if column.button(example["name"], key=f"intake_example_{example['id']}", width="stretch"):
                st.session_state.intake_text = example["description"][lang]

        description = st.text_area(t("describe_label", lang), key="intake_text", height=110,
                                   placeholder=t("describe_placeholder", lang))

        button, note = st.columns([1, 4], vertical_alignment="center")
        note.caption(t("new_privacy", lang))
        if button.button(t("read_button", lang), type="primary"):
            try:
                with st.spinner(t("reading", lang)):
                    result = model.extract_facts(description)
            except model.ModelError as error:
                st.error(t(f"err_{error.code}", lang))
            else:
                st.session_state.intake_description = description.strip()
                st.session_state.intake_name = result["name"] or ""
                st.session_state.intake_mode = result["mode"]
                st.session_state.intake_extracted = result["facts"]
                st.session_state.intake_dropped = result["dropped"]
                st.session_state.intake_stage = "confirm"
                st.rerun()

    # ---- 2. Confirm --------------------------------------------------------
    elif stage == "confirm":
        extracted = st.session_state.intake_extracted
        # The buttons sit next to the title, so they are always visible without scrolling.
        title, ok, again = st.columns([4, 1.3, 1], vertical_alignment="center")
        title.markdown(f'#### {t("confirm_title", lang)}')
        confirmed = ok.button(t("confirm_button", lang), type="primary", width="stretch")
        restart = again.button(t("back", lang), width="stretch")
        st.caption(t("confirm_intro", lang))
        if st.session_state.intake_dropped:
            names = ", ".join(t(f"field_{f}", lang) for f in st.session_state.intake_dropped)
            st.warning(f'{t("dropped", lang)}: {names}')

        # The name and the facts are shown in a grid of four columns, so the screen stays short.
        # Under each fact: where it came from. The words it came from are in the (?) tooltip.
        cells = st.columns(4)
        with cells[0]:
            name = st.text_input(t("tool_name", lang), value=st.session_state.intake_name, key="intake_name_box")

        chosen = {}
        for position, (fact, item) in enumerate(extracted.items(), start=1):
            if position % 4 == 0:
                cells = st.columns(4)
            with cells[position % 4]:
                quote = f'{t("quote", lang)}: "{item["quote"]}"' if item["quote"] else None
                chosen[fact] = fact_input(fact, item["value"], f"fact_{fact}", lang, help=quote)
                st.caption(t(f"src_{item['source']}", lang))

        if confirmed:
            if not name.strip():
                st.error(t("err_name", lang))
            elif "invalid" not in chosen.values():
                st.session_state.intake_name = name.strip()
                st.session_state.intake_facts = {f: v for f, v in chosen.items() if v is not None}
                # A fact the user changed is no longer "from the description": it is their answer.
                st.session_state.intake_sources = {
                    f: (extracted[f]["source"] if v == extracted[f]["value"] else "answer")
                    for f, v in chosen.items() if v is not None
                }
                st.session_state.intake_asked = []
                st.session_state.intake_stage = "questions"
                st.rerun()
        if restart:
            _reset()
            st.rerun()

    # ---- 3. Questions ------------------------------------------------------
    elif stage == "questions":
        draft = _draft_system()
        asked = st.session_state.intake_asked
        questions = followup.current_round(draft, skip=asked)

        if not questions:
            st.session_state.intake_stage = "done"
            st.rerun()

        st.markdown(f'#### {t("q_title", lang)}')
        st.caption(t("q_round1" if questions[0]["round"] == 1 else "q_round2", lang) + " " + t("q_skip_hint", lang))

        # Questions in two columns. "Why we ask" is in the (?) tooltip next to each question.
        with st.form("intake_questions"):
            answers = {}
            for position, q in enumerate(questions):
                if position % 2 == 0:
                    cells = st.columns(2)
                with cells[position % 2]:
                    why = f'{t("q_why", lang)}: {q["why"][lang]}' if q["why"] else None
                    answers[q["fact"]] = fact_input(q["fact"], None, f"q_{q['fact']}", lang,
                                                    label=q["question"][lang], help=why)
                    notes = []
                    if q["rules"]:
                        notes.append(f'{t("q_needed_by", lang)} {len(q["rules"])} {t("q_rules", lang)}')
                    if q["fact"] in impact.factor_names():
                        notes.append(t("q_impact", lang))
                    st.caption(" · ".join(notes))
            submitted = st.form_submit_button(t("q_submit", lang), type="primary")

        if submitted and "invalid" not in answers.values():
            for fact, value in answers.items():
                asked.append(fact)                      # asked once, never asked again
                if value is not None:
                    st.session_state.intake_facts[fact] = value
                    st.session_state.intake_sources[fact] = "answer"
            st.rerun()

    # ---- 4. Done -----------------------------------------------------------
    else:
        if "intake_saved_id" not in st.session_state:
            system = registry.add_system(
                systems, st.session_state.intake_name, st.session_state.intake_description,
                st.session_state.intake_facts, st.session_state.intake_sources,
                # Keep the words the model relied on, as evidence for the report.
                quotes={f: item["quote"] for f, item in st.session_state.intake_extracted.items()
                        if item["quote"] and st.session_state.intake_sources.get(f) == "description"},
            )
            registry.save_registry(systems)
            sources = list(st.session_state.intake_sources.values())
            audit.log_action("intake", "new_checkup", system["id"], {
                "read_by": st.session_state.intake_mode,
                "from_description": sources.count("description"),
                "guessed": sources.count("guessed"),
                "from_answers": sources.count("answer"),
                "questions_asked": len(st.session_state.intake_asked),
            })
            # Remember what the rules look like now, so a later rule change can be noticed.
            review.take_snapshot(system)
            registry.save_registry(systems)
            st.session_state.intake_saved_id = system["id"]

        system = registry.get_system(systems, st.session_state.intake_saved_id)
        st.subheader(f'{t("done_title", lang)}: {system["name"]}')
        st.success(t("done_saved", lang))

        data = report_view.render(system, lang, key="intake_results", systems=systems)
        check = data["check"]

        # Write the check in the audit log, once.
        if "intake_check_logged" not in st.session_state:
            audit.log_action("checker", "check_run", system["id"], {"counts": check["counts"],
                                                                     "impact_level": check["impact"]["level"]})
            st.session_state.intake_check_logged = True

        if st.button(t("new_again", lang)):
            _reset()
            st.rerun()
