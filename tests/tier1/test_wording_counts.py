"""Three sentences read right when a count is 1, or when the AI writes the missing fact as a sentence.

Review status at G2: "1 of them needs your decision" (not "need"). G2's "AI can't tell" question:
"Nobody has confirmed whether the fund is registered ... in Spain." (not "Whether ... Spain.."). G3's
acknowledgement: "the 1 rejected rule" (not "rules"). Stand-in agents; no model call.
"""

from backend.db.connection import connect, init_db
from tests import flow


def _at_g2(settings):
    init_db(settings.database_path)
    conn = connect(settings.database_path)
    run_id = flow.start_to_g1(conn, settings, demo=True)
    for n in flow.RULES:
        flow.approve_rule(conn, run_id, n, rule=flow.DEMO_RULES[n], who=flow.DEMO_WHO[n])
    flow.reject_rule(conn, run_id, flow.DEMO_N, "Quote doesn't support the rule")
    flow.finish_g1(conn, settings, run_id)
    return conn, run_id


def test_one_unsure_answer_needs_a_decision(settings, specialist_client):
    _, run_id = _at_g2(settings)
    page = specialist_client.get(f"/specialist/runs/{run_id}").text
    assert "<b>1 of them</b> needs your decision because AI can't tell." in page


def test_the_missing_fact_reads_as_part_of_the_question(settings, specialist_client):
    _, run_id = _at_g2(settings)
    page = specialist_client.get(f"/specialist/runs/{run_id}/g2").text
    assert "Nobody has confirmed whether the fund is registered" in page
    assert "Nobody has confirmed Whether" not in page and ".." not in page


def test_one_rejected_rule_is_singular_at_publish(settings, specialist_client):
    conn, run_id = _at_g2(settings)
    for n in flow.APPLIES_NS:
        flow.answer(conn, run_id, n, "confirm", "applies")
    flow.answer(conn, run_id, flow.UNSURE_N, "decide", "applies", "Not confirmed in fund records yet")
    flow.answer(conn, run_id, flow.DOES_NOT_APPLY_N, "confirm", "does_not_apply")
    flow.finish_g2(conn, settings, run_id)
    page = specialist_client.get(f"/specialist/runs/{run_id}/g3").text
    assert "I've read the 1 rejected rule and the " in page
    assert "unused paragraphs above." in page            # 7 of them, so still plural
