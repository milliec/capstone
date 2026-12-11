"""T-WHO-3 (SAD CR-007, DL-67): a rule whose role fails the H-115 role check asks for "who files".

The extractor sometimes writes who a rule COVERS into the role field ("Foreign undertakings ...
registered with the CNMV ..."). The H-115 role check flags it. Since DL-67 approving such a rule also
needs a "who files" choice from the DL-39 list, as for a source that names nobody, so the model's text
never reaches the General Partner as "who files".

Here rule 1's role is replaced by its own applicability subject (what the real extractor did in the
tuning run). Its source names a filer, so before DL-67 no choice was asked and the GP saw the subject.
Stand-in mode only; no model call.
"""

import pytest

from backend.db.connection import connect, init_db
from backend.domain.schemas import Row
from backend.runtime import agents
from backend.services import calendar, decisions, runs
from backend.services.refusals import Refused
from tests import flow

# Rule 1 (stand-in): the source names "fund administrator"; this is who the rule COVERS.
COVERED = "Each undertaking for collective investment within the scope of this circular"
CHOSEN = "Auditor"          # a party no other demo rule uses, so it is easy to find on the calendar
REASON = "The role names who the rule covers; I set who files instead"


@pytest.fixture
def conn(settings):
    init_db(settings.database_path)
    return connect(settings.database_path)


@pytest.fixture
def covered_party_as_role(monkeypatch):
    """The extractor writes rule 1's applicability subject into its role field. Nothing else changes."""
    real = agents.extract_rows

    def extract(settings, **kwargs):
        rows = real(settings, **kwargs)
        if kwargs["document_id"] == "SRC-CSSF15627":
            rows = [Row.model_validate({**rows[0].model_dump(), "responsible_role": COVERED}), *rows[1:]]
        return rows
    monkeypatch.setattr(agents, "extract_rows", extract)


def _view_row(conn, run_id, n):
    return decisions.get_g1_view(conn, runs.get_run(conn, run_id))["rows"][n - 1]


def test_t_who_3_a_failed_role_asks_for_who_files_and_the_card_still_shows_the_ai_text(
        conn, settings, covered_party_as_role, specialist_client):
    run_id = flow.start_to_g1(conn, settings)
    rule_1 = _view_row(conn, run_id, 1)
    assert any(m.startswith("The role") for m in rule_1["code_flags"])     # the H-115 role check failed
    assert rule_1["needs_who_files"] is True                               # so the choice is asked
    assert rule_1["source_silent"] is False                                # though the source is not silent

    page = specialist_client.get(f"/specialist/runs/{run_id}/g1").text
    # The card shows what the AI wrote (marked by the flag), not "Not stated in source".
    assert COVERED in page
    # The picker's heading says why it is asked; the silent rules keep theirs.
    assert "Who files this? The AI&#39;s answer didn&#39;t pass the check." in page
    assert "Who files this? The source doesn&#39;t say." in page


def test_t_who_3_a_row_whose_role_passes_offers_no_choice(conn, settings):
    run_id = flow.start_to_g1(conn, settings, demo=True)
    for n in (*flow.RULES, flow.DEMO_N):
        row = _view_row(conn, run_id, n)
        assert row["code_flags"] == [] or n == flow.DEMO_N
        # Nothing new is asked: the choice is asked exactly when the source is silent.
        assert row["needs_who_files"] is row["source_silent"], f"rule {n}"
    # The demo row is code's, not a model's, so the role check does not run on it.
    assert _view_row(conn, run_id, flow.DEMO_N)["code_flags"] == []


def test_t_who_3_approving_without_a_choice_is_refused_and_logged(conn, settings, covered_party_as_role):
    run_id = flow.start_to_g1(conn, settings)
    row_id = f"ROW-{run_id}-1"
    refusals = "SELECT COUNT(*) FROM audit_log WHERE event_type = 'refusal' AND subject_id = ?"
    before = conn.execute(refusals, (row_id,)).fetchone()[0]

    for who, code in ((None, "WHO_FILES_REQUIRED"), ("  ", "WHO_FILES_REQUIRED"),
                      (COVERED, "VALIDATION"), ("GP", "VALIDATION")):
        with pytest.raises(Refused) as caught:
            flow.approve_rule(conn, run_id, 1, who=who, reason=REASON)
        assert caught.value.refusal.code == code, who
    assert conn.execute(refusals, (row_id,)).fetchone()[0] == before + 4    # each refusal audited
    assert conn.execute("SELECT COUNT(*) FROM row_decisions WHERE row_id = ?", (row_id,)).fetchone()[0] == 0

    # The code flag still needs its written reason, as before DL-67.
    with pytest.raises(Refused) as caught:
        flow.approve_rule(conn, run_id, 1, who=CHOSEN, reason=None)
    assert caught.value.refusal.code == "REASON_REQUIRED"

    flow.approve_rule(conn, run_id, 1, who=CHOSEN, reason=REASON)
    stored = conn.execute("SELECT who_files FROM row_decisions WHERE row_id = ?", (row_id,)).fetchone()
    assert stored["who_files"] == CHOSEN


def test_t_who_3_the_gp_calendar_shows_the_choice_never_the_covered_party(
        conn, settings, covered_party_as_role, gp_client):
    run_id = flow.start_to_g1(conn, settings)
    for n in flow.RULES:
        if n == 1:
            flow.approve_rule(conn, run_id, 1, rule=flow.DEMO_RULES[1], who=CHOSEN, reason=REASON)
        else:
            flow.approve_rule(conn, run_id, n, rule=flow.DEMO_RULES[n], who=flow.DEMO_WHO[n],
                              reason="Read" if n == flow.FLAGGED_N else None)
    flow.finish_g1(conn, settings, run_id)
    for n in flow.APPLIES_NS:
        flow.answer(conn, run_id, n, "confirm", "applies")
    flow.answer(conn, run_id, flow.UNSURE_N, "decide", "applies", "Not confirmed in fund records yet")
    flow.answer(conn, run_id, flow.DOES_NOT_APPLY_N, "confirm", "does_not_apply")
    flow.finish_g2(conn, settings, run_id)
    flow.publish(conn, run_id)

    # The calendar's own data: every entry of rule 1 says the specialist's choice.
    published = calendar.get_published_calendar(conn, "FND-DEMO-01")
    rule_1 = [e for e in published["entries"] if e["row_id"] == f"ROW-{run_id}-1"]
    assert rule_1 and {e["who_files_label"] for e in rule_1} == {CHOSEN}
    assert all(COVERED.lower() not in e["who_files_label"].lower() for e in published["entries"])

    # And the pages: the covered party is never printed as "who files". (Its words still appear in
    # the quote, which is right: only the "who files" cell must not say it.)
    for view in ("month", "year", "list"):
        page = gp_client.get(f"/calendar?view={view}")
        assert page.status_code == 200
        assert f'data-label="Who files">{COVERED.capitalize()}' not in page.text
        assert f"<small>{COVERED.capitalize()}</small>" not in page.text
    assert f'data-label="Who files">{CHOSEN}</td>' in gp_client.get("/calendar?view=list").text
