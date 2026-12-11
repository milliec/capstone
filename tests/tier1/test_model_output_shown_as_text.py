"""CR-015's display test: model output that contains HTML is shown as text, never as markup (H-118, SEC-010).

The SAD (CR-015): "Model output is stored and shown as text: the page templates escape every value
automatically, and no model output is ever marked as safe HTML." Its named evidence: "A display test:
model output containing HTML is shown as text."

How: the stand-in agents' answers get a small piece of HTML added to three free-text fields a model
writes, then the review runs through its real steps (guardrails, storing, gates, publish):
  - the extractor's rule name (`obligation_name`): shown on G1, G2, G3 and the GP calendar;
  - the verifier's flag `explanation`: shown on G1, in the flag's "The rule says" slot;
  - the judge's `reasoning` for rule 1: shown on G2, and on the GP calendar as the "why" once confirmed.
Each page must show the escaped form (`&lt;script&gt;...`) and never the raw tags. The test also
checks the payload was STORED as written, so a pass means "escaped on display", not "removed on the way in".
Stand-in agents; no model call.
"""

import copy

import pytest

from backend.db.connection import connect, init_db
from backend.runtime import agents
from tests import flow

# The planted HTML. No quotes in it, so its escaped form is easy to write out exactly.
# (Jinja escapes < > & " and ', so the escaped form below is what an escaping page must contain.)
PAYLOAD = "<script>cr015()</script><b>cr015</b>"
ESCAPED = "&lt;script&gt;cr015()&lt;/script&gt;&lt;b&gt;cr015&lt;/b&gt;"
RAW_TAGS = ("<script>cr015()", "<b>cr015</b>")

RULE_1_DOCUMENT = "SRC-CSSF15627"            # stage A's first document; its one row is rule 1
RULE_1_PARAGRAPH = "SRC-CSSF15627-P2"        # the judge's answer for rule 1 is keyed by this
FLAGGED_PARAGRAPH = "SRC-UCILAW-P3"          # the one stand-in flag (rule 3, flow.FLAGGED_N)


@pytest.fixture
def markup_in_model_output(monkeypatch):
    """Every stand-in answer as usual, plus PAYLOAD in the three free-text fields above.

    `agents._stand_in` is cached (read once), so this works on a deep copy and never changes the
    cached answers other tests read."""
    real = agents._stand_in

    def with_markup(name):
        answers = copy.deepcopy(real(name))
        if name == "extractor":
            answers[RULE_1_DOCUMENT][0]["obligation_name"] += " " + PAYLOAD
        elif name == "verifier":
            for flag in answers[FLAGGED_PARAGRAPH]:
                flag["explanation"] += " " + PAYLOAD
        elif name == "judge":
            answers[RULE_1_PARAGRAPH]["reasoning"] += " " + PAYLOAD
        return answers

    monkeypatch.setattr(agents, "_stand_in", with_markup)


def _shown_as_text(page: str, where: str, times: int = 1) -> None:
    """The page carries the escaped payload (at least `times` times) and never the raw tags."""
    for raw in RAW_TAGS:
        assert raw not in page, f"{where}: raw markup {raw!r} reached the page"
    assert page.count(ESCAPED) >= times, f"{where}: escaped payload shown {page.count(ESCAPED)} times"


def test_model_output_with_html_is_shown_as_text_on_g1_g2_g3_and_the_gp_calendar(
        settings, markup_in_model_output, specialist_client, gp_client):
    init_db(settings.database_path)
    conn = connect(settings.database_path)

    # Stage A: the payload went through the real guardrails and was stored exactly as written.
    run_id = flow.start_to_g1(conn, settings)
    rule_1 = f"ROW-{run_id}-1"
    rule_3 = f"ROW-{run_id}-{flow.FLAGGED_N}"
    name = conn.execute("SELECT obligation_name FROM rows WHERE row_id = ?", (rule_1,)).fetchone()[0]
    explanation = conn.execute("SELECT explanation FROM flags WHERE row_id = ?", (rule_3,)).fetchone()[0]
    assert PAYLOAD in name and PAYLOAD in explanation          # stored raw: escaping is the page's job

    # G1: the rule name (rule 1) and the flag's explanation (rule 3).
    g1 = specialist_client.get(f"/specialist/runs/{run_id}/g1")
    assert g1.status_code == 200
    _shown_as_text(g1.text, "G1", times=2)

    # G2: the rule name and the judge's reasoning (rule 1).
    for n in flow.RULES:
        flow.approve_rule(conn, run_id, n, rule=flow.DEMO_RULES[n], who=flow.DEMO_WHO[n])
    flow.finish_g1(conn, settings, run_id)
    reasoning = conn.execute("SELECT reasoning FROM verdicts WHERE row_id = ?", (rule_1,)).fetchone()[0]
    assert PAYLOAD in reasoning
    g2 = specialist_client.get(f"/specialist/runs/{run_id}/g2")
    assert g2.status_code == 200
    _shown_as_text(g2.text, "G2", times=2)

    # G3 and the published GP calendar: rule 1 confirmed, so the judge's reasoning is the GP's "why".
    for n in flow.APPLIES_NS:
        flow.answer(conn, run_id, n, "confirm", "applies")
    flow.answer(conn, run_id, flow.UNSURE_N, "decide", "applies", "Not confirmed in fund records yet")
    flow.answer(conn, run_id, flow.DOES_NOT_APPLY_N, "confirm", "does_not_apply")
    flow.finish_g2(conn, settings, run_id)
    g3 = specialist_client.get(f"/specialist/runs/{run_id}/g3")
    assert g3.status_code == 200
    _shown_as_text(g3.text, "G3")

    flow.publish(conn, run_id)
    for view in ("month", "list"):
        page = gp_client.get(f"/calendar?view={view}")
        assert page.status_code == 200
        _shown_as_text(page.text, f"GP calendar ({view} view)")
    conn.close()
