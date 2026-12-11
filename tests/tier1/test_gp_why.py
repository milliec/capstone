"""The General Partner's "why" is the reason of whoever made the final G2 decision (SAD W-17).

Confirm: the judge's reasoning, as confirmed. Overrule: the specialist's written reason. Decide
("AI can't tell"): the specialist's written reason. G1 reasons are specialist-only and never shown.
The rule line ("Monthly rule: due ...") still follows the reason. Stand-in agents; no model call.
"""

from backend.db.connection import connect, init_db
from backend.services import FUND_ID, calendar, runs
from tests import flow

OVERRULE_REASON = "The fund registered for VAT in Luxembourg this year."
DECIDE_REASON = "Registration in Spain is not yet confirmed in the fund records."
G1_REASON = "Checked: the law itself sets the deadline"     # flow.FLAG_REASON, typed at G1


def _published_review(settings):
    """Rules 1 to 6 approved; answers: confirm 1, 2, 3, 5; decide 4; overrule 6 to "applies"."""
    init_db(settings.database_path)
    conn = connect(settings.database_path)
    run_id = flow.start_to_g1(conn, settings)
    for n in flow.RULES:
        flow.approve_rule(conn, run_id, n, rule=flow.DEMO_RULES[n], who=flow.DEMO_WHO[n])
    flow.finish_g1(conn, settings, run_id)
    for n in flow.APPLIES_NS:
        flow.answer(conn, run_id, n, "confirm", "applies")
    flow.answer(conn, run_id, flow.UNSURE_N, "decide", "applies", DECIDE_REASON)
    flow.answer(conn, run_id, flow.DOES_NOT_APPLY_N, "override", "applies", OVERRULE_REASON)
    flow.finish_g2(conn, settings, run_id)
    flow.publish(conn, run_id)
    return conn, run_id


def _first_entry_per_rule(entries, run_id):
    first = {}
    for e in entries:
        first.setdefault(e["row_id"], e)
    return {n: first[f"ROW-{run_id}-{n}"] for n in flow.RULES if f"ROW-{run_id}-{n}" in first}


def test_the_gp_reads_the_reason_of_whoever_made_the_final_decision(settings):
    conn, run_id = _published_review(settings)
    judge = {r["row_id"]: r["reasoning"] for r in conn.execute("SELECT row_id, reasoning FROM verdicts")}
    published = calendar.get_published_calendar(conn, FUND_ID)
    entries = _first_entry_per_rule(published["entries"], run_id)

    # Confirm: the judge's reasoning, as confirmed.
    assert entries[1]["reason"] == judge[f"ROW-{run_id}-1"].strip()
    # Decide ("AI can't tell") and overrule: the specialist's written reason, not the judge's.
    assert entries[flow.UNSURE_N]["reason"] == DECIDE_REASON
    assert entries[flow.DOES_NOT_APPLY_N]["reason"] == OVERRULE_REASON
    # The "why" is the reason, then the rule line that says when it falls due.
    for e in entries.values():
        assert e["reason"]
        assert e["why"] == f"{e['reason']} {e['rule_line']}"


def test_a_reason_without_a_full_stop_gets_one_before_the_rule_line(settings):
    init_db(settings.database_path)
    conn = connect(settings.database_path)
    run_id = flow.to_g3(conn, settings)          # rule 4 decided with "Not confirmed in fund records yet"
    e4 = _first_entry_per_rule(calendar.get_g3_view(conn, runs.get_run(conn, run_id))["entries"],
                               run_id)[flow.UNSURE_N]
    assert e4["why"].startswith("Not confirmed in fund records yet. Quarterly rule: due")


def test_the_g3_page_shows_the_same_why_the_gp_will_read(settings):
    conn, run_id = _published_review(settings)
    g3 = calendar.get_g3_view(conn, runs.get_run(conn, run_id))["entries"]
    gp = calendar.get_published_calendar(conn, FUND_ID)["entries"]
    assert [e["why"] for e in g3] == [e["why"] for e in gp]


def test_the_gp_page_shows_the_reasons_and_never_a_g1_reason(settings, gp_client):
    _published_review(settings)
    page = gp_client.get("/calendar?view=list").text
    assert DECIDE_REASON in page and OVERRULE_REASON in page
    assert G1_REASON not in page                    # G1 reasons are specialist-only (W-17)
