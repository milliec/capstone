"""H-125 (SAD W-16, ux.md page 7 item 7): the "Who files" words the General Partner reads.

Two faults found in the CR-019 copy review (ux-review.md C-2, C-3):
  C-2  the AI's role text went through `str.capitalize()`, which lower-cases everything after the
       first letter, so "CNMV" printed as "Cnmv" and "Part II" as "Part ii".
  C-3  when the specialist chose "Not known" at G1, the GP saw the stored value "not known" (and
       "filed by not known" in the Due next card). W-16 and ux.md say "Not confirmed".
Stand-in mode only; no model call.
"""

import pytest

from backend.db.connection import connect, init_db
from backend.services import calendar
from tests import flow

NOT_KNOWN = "not known"        # the stored VALUE of the "Not known" choice (decisions.FILING_PARTIES)


# --- The label on its own (C-2 and C-3) ---------------------------------------------------------

def test_only_the_first_letter_of_the_ai_role_is_capitalised():
    """C-2: names keep their own capitals; only the first letter is raised."""
    label = calendar.who_files_label(chosen=None, needs_who_files=False,
                                     responsible_role="local agent registered with the CNMV in Spain")
    assert label == "Local agent registered with the CNMV in Spain"
    assert calendar.who_files_label(None, False, "AIFM") == "AIFM"
    assert calendar.who_files_label(None, False, "fund administrator") == "Fund administrator"


def test_not_known_reads_not_confirmed_and_a_choice_is_shown_as_chosen():
    """C-3: "not known" never reaches the GP; a missing choice says the same."""
    assert calendar.who_files_label(NOT_KNOWN, True, "anything") == "Not confirmed"
    # A rule approved before DL-67 that needed a choice and has none: the same meaning, same words.
    assert calendar.who_files_label(None, True, "anything") == "Not confirmed"
    assert calendar.who_files_label("Local reporting agent (Spain)", True, "x") == (
        "Local reporting agent (Spain)")


# --- On the pages (the handoff asks for C-3 to be confirmed on a rendered page) ----------------

@pytest.fixture
def conn(settings):
    init_db(settings.database_path)
    return connect(settings.database_path)


def test_the_gp_calendar_prints_not_confirmed_when_the_specialist_chose_not_known(
        conn, settings, gp_client):
    """Rule 2's source names no filer, so G1 asks "who files"; the specialist picks "Not known"."""
    run_id = flow.start_to_g1(conn, settings)
    for n in flow.RULES:
        who = NOT_KNOWN if n == 2 else flow.DEMO_WHO[n]
        flow.approve_rule(conn, run_id, n, rule=flow.DEMO_RULES[n], who=who)
    flow.finish_g1(conn, settings, run_id)
    for n in flow.APPLIES_NS:                     # rule 2 applies, so it is on the calendar
        flow.answer(conn, run_id, n, "confirm", "applies")
    flow.answer(conn, run_id, flow.UNSURE_N, "decide", "applies", "Not confirmed in fund records yet")
    flow.answer(conn, run_id, flow.DOES_NOT_APPLY_N, "confirm", "does_not_apply")
    flow.finish_g2(conn, settings, run_id)
    flow.publish(conn, run_id)

    published = calendar.get_published_calendar(conn, "FND-DEMO-01")
    rule_2 = [e for e in published["entries"] if e["row_id"] == f"ROW-{run_id}-2"]
    assert rule_2 and {e["who_files_label"] for e in rule_2} == {"Not confirmed"}

    for view in ("month", "year", "list"):
        page = gp_client.get(f"/calendar?view={view}")
        assert page.status_code == 200
        assert "not known" not in page.text.lower()        # nowhere, in any case, Due next card included
    assert 'data-label="Who files">Not confirmed</td>' in gp_client.get("/calendar?view=list").text
