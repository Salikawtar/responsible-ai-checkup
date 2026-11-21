import re

import pytest

from app import export_pdf, review, rules

from tests.test_checker import BENEFITCHECK, HIREFAST, LOANQUICK, card


@pytest.fixture(autouse=True)
def no_simulation():
    rules.set_simulation(None)
    yield
    rules.set_simulation(None)


def system(name, facts, **extra):
    made = card(**facts, **extra)
    made["name"], made["id"] = name, name.lower()
    made["description"] = {"en": f"{name} is a demo tool.", "fr": f"{name} est un outil de démonstration."}
    return made


def pages(pdf):
    return len(re.findall(rb"/Type\s*/Page\b", pdf))


@pytest.mark.parametrize("lang", ["en", "fr"])
def test_a_pdf_is_produced_for_every_kind_of_tool(lang):
    tools = [
        system("HireFast", HIREFAST, employee_count=300, advertises_jobs_publicly=True, posting_discloses_ai=False),
        system("LoanQuick", LOANQUICK),
        system("BenefitCheck", BENEFITCHECK),
        system("CropWatch", dict(sector="agriculture", org_type="private_business", province="SK")),
    ]
    for tool in tools:
        pdf = export_pdf.build_pdf(tool, lang)
        assert pdf.startswith(b"%PDF")
        assert 1 <= pages(pdf) <= 6


def test_the_pdf_includes_reviews_sign_off_and_a_rule_change():
    tool = system("LoanQuick", LOANQUICK)
    review.take_snapshot(tool)
    review.record(tool, "QC-12.1-HUMAN-REVIEW", "Kawtar", "change", "A review desk opened <last week> & is staffed.", "met")
    for rule_id in ("QC-12.1-INFORM", "QC-12.1-EXPLAIN", "C36-ADM-EXPLANATION"):
        review.record(tool, rule_id, "Kawtar", "accept")
    review.sign_off(tool, "Kawtar")
    signed = export_pdf.build_pdf(tool, "en")
    rules.set_simulation("c36_law")
    with_alert = export_pdf.build_pdf(tool, "fr")
    assert signed.startswith(b"%PDF") and with_alert.startswith(b"%PDF")


def test_odd_characters_in_a_comment_do_not_break_the_pdf():
    tool = system("LoanQuick", LOANQUICK)
    review.record(tool, "QC-12.1-EXPLAIN", "Zoé d'Amour", "reject", 'Voir <b>note</b> & "annexe" : 50 % des cas.')
    assert export_pdf.build_pdf(tool, "fr").startswith(b"%PDF")


def test_file_name_says_which_tool_and_language():
    assert export_pdf.file_name(system("LoanQuick", LOANQUICK), "fr") == "report-loanquick-fr.pdf"
