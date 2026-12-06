"""H-115: the two "copy the wording exactly" checks on the extractor's rows (plain code, no model).

  1. APPLICABILITY: the row's applicability sentence must be word for word in its own paragraph
     (the same string rule as the quote check, QN-1: whitespace folded, nothing else).
  2. ROLE: the responsible-role field holds exactly "not stated in source", or a party the
     document's text names. It is never the applicability subject, even when that text is in the
     source.

A failure FLAGS the row at G1 (the row stays, and the specialist can still approve it, with a written
reason, like a row the verifier flagged); it does not drop the row and it does not block approval,
unlike a failed quote check. The checks run in code, so
no model can overrule them. Tests use the mock source paragraphs (as test_quote_check.py does) and
never the answer key.
"""

import pytest

from backend.db.connection import connect, init_db
from backend.domain import sources
from backend.domain.copy_check import NOT_STATED, check_applicability_copy, check_responsible_role
from backend.domain.schemas import Row
from backend.runtime import agents, stages
from backend.services import FUND_ID, decisions, runs, stage_store
from backend.services.refusals import Refused


@pytest.fixture(scope="module")
def paragraphs():
    return {p["paragraph_id"]: p["text"] for p in sources.load_paragraphs()}


def _document(paragraphs, document_id):
    return {pid: text for pid, text in paragraphs.items() if pid.startswith(document_id + "-P")}


# --- Half 1: the applicability sentence ----------------------------------------------------------

P2 = "SRC-UCILAW-P2"
COPY = "Undertakings for collective investment established in Luxembourg"


def test_an_exact_copy_passes(paragraphs):
    result = check_applicability_copy(COPY, P2, paragraphs)
    assert result.passed and result.result == "pass" and result.mismatch is None


def test_a_copy_across_a_line_wrap_passes(paragraphs):
    assert check_applicability_copy(COPY.replace(" ", "\n  "), P2, paragraphs).passed


def test_a_word_added_fails(paragraphs):
    result = check_applicability_copy("Undertakings for collective investment established in the Luxembourg",
                                      P2, paragraphs)
    assert not result.passed and P2 in result.mismatch


def test_a_word_dropped_fails(paragraphs):
    assert not check_applicability_copy("Undertakings for investment established in Luxembourg",
                                        P2, paragraphs).passed


def test_a_paraphrase_fails(paragraphs):
    assert not check_applicability_copy("The undertaking is established in Luxembourg.",
                                        P2, paragraphs).passed


def test_a_changed_capital_fails(paragraphs):
    assert not check_applicability_copy(COPY.lower(), P2, paragraphs).passed


def test_wording_from_another_paragraph_fails(paragraphs):
    """The sentence must come from the paragraph the row cites, not any paragraph."""
    assert not check_applicability_copy(COPY, "SRC-UCILAW-P3", paragraphs).passed


def test_an_empty_sentence_or_a_bad_paragraph_fails(paragraphs):
    assert not check_applicability_copy("", P2, paragraphs).passed
    assert not check_applicability_copy("   \n", P2, paragraphs).passed
    assert not check_applicability_copy(COPY, None, paragraphs).passed
    assert not check_applicability_copy(COPY, "SRC-UCILAW-P9", paragraphs).passed


# --- Half 2: the responsible-role field ---------------------------------------------------------

def test_the_marker_passes_when_spelt_exactly(paragraphs):
    document = _document(paragraphs, "SRC-VATLAW")
    assert NOT_STATED == "not stated in source"
    assert check_responsible_role(NOT_STATED, "Every taxable person", document).passed


@pytest.mark.parametrize("near_miss", ["Not stated in source", "not stated", "not stated in the source",
                                       "none", "n/a", ""])
def test_a_near_miss_of_the_marker_fails(paragraphs, near_miss):
    document = _document(paragraphs, "SRC-VATLAW")
    result = check_responsible_role(near_miss, "Every taxable person", document)
    assert not result.passed and result.mismatch


def test_a_party_named_elsewhere_in_the_same_document_passes(paragraphs):
    """The filer may be named in a neighbouring paragraph of the document, not the cited one."""
    document = _document(paragraphs, "SRC-CSSF15627")
    assert "fund administrator" in " ".join(document["SRC-CSSF15627-P3"].split())   # the source wraps mid-phrase
    assert check_responsible_role("fund administrator", "Each undertaking for collective investment",
                                  document).passed


def test_a_party_the_document_does_not_name_fails(paragraphs):
    document = _document(paragraphs, "SRC-CSSF15627")
    assert not check_responsible_role("depositary", "Each undertaking", document).passed


def test_a_party_in_another_document_fails(paragraphs):
    """Only this document counts: "local reporting agent" is named in the Spanish source, not here."""
    document = _document(paragraphs, "SRC-CSSF15627")
    assert not check_responsible_role("local reporting agent", "Each undertaking", document).passed


def test_a_changed_capital_in_a_party_fails(paragraphs):
    document = _document(paragraphs, "SRC-CSSF15627")
    assert not check_responsible_role("Fund administrator", "Each undertaking", document).passed


def test_half_a_word_is_not_a_party(paragraphs):
    document = _document(paragraphs, "SRC-CSSF15627")
    assert not check_responsible_role("fund admin", "Each undertaking", document).passed


def test_the_applicability_subject_is_refused_even_when_the_source_says_it(paragraphs):
    """The regression this fix exists for: the source says "Registered entities", so a plain
    "is it in the text" test would accept it. It is the applicability subject, so it is refused."""
    document = _document(paragraphs, "SRC-RBELAW")
    assert "Registered entities" in " ".join(document["SRC-RBELAW-P1"].split())
    result = check_responsible_role("Registered entities", "Registered entities", document)
    assert not result.passed and "applicability" in result.mismatch
    # Also when the applicability sentence is longer than the role value.
    assert not check_responsible_role("Registered entities",
                                      "Registered entities must file any change", document).passed
    # And when the role is the head of a longer applicability subject.
    cssf = _document(paragraphs, "SRC-CSSF15627")
    assert not check_responsible_role("Each undertaking for collective investment",
                                      "Each undertaking for collective investment within the scope of this circular",
                                      cssf).passed


def test_an_invented_subject_with_an_ellipsis_fails(paragraphs):
    document = _document(paragraphs, "SRC-CNMV")
    assert not check_responsible_role("Foreign undertakings … Spain",
                                      "Foreign undertakings for collective investment", document).passed


# --- G1: the row is flagged, kept, and still decidable ------------------------------------------
# The checks are worked out when the G1 page is built, from the stored row and its stored paragraphs
# (derived, never stored, like the open-question note). So there is no new table.

@pytest.fixture
def conn(settings):
    init_db(settings.database_path)
    return connect(settings.database_path)


def _stored_run(conn, settings, demo=False):
    """Stage A (stand-in) run and stored, the way a review reaches G1."""
    run_id = runs.start_run(conn, settings, lambda *a, **k: None, fund_id=FUND_ID,
                            started_by="specialist-1", demo_planted_row=demo, demo_fail_step1=False)
    run = runs.get_run(conn, run_id)
    outputs = stages._stage_a(conn, settings, run)
    for unit in conn.execute("SELECT unit_id FROM units WHERE run_id = ? AND stage = 'A'", (run_id,)).fetchall():
        stage_store.mark_unit(conn, run, "A", unit["unit_id"], "done")
    assert stage_store.store_stage_outputs(conn, run_id=run_id, fund_id=FUND_ID, stage="A",
                                           stage_attempt=1, outputs=outputs)
    return runs.get_run(conn, run_id)


def test_the_stand_in_rows_pass_both_checks_so_the_happy_path_has_no_new_flags(conn, settings):
    run = _stored_run(conn, settings)
    view = decisions.get_g1_view(conn, run)
    assert len(view["rows"]) == 6
    assert all(r["code_flags"] == [] for r in view["rows"])
    assert view["summary"]["flags"] == 1                          # still only the checker's one flag


def _bad_extractor(real_extract, applicability, role):
    """An extractor that returns the stand-in rows, with the first document's two fields changed.

    A field given as None is left as the stand-in wrote it, so one half can be bad on its own."""
    def extract(settings, **kwargs):
        rows = real_extract(settings, **kwargs)
        if kwargs["document_id"] == "SRC-CSSF15627":
            changes = {"applicability_rule": applicability, "responsible_role": role}
            rows = [Row.model_validate({**rows[0].model_dump(),
                                        **{k: v for k, v in changes.items() if v is not None}})]
        return rows
    return extract


def test_a_bad_row_is_flagged_at_g1_kept_and_approvable_with_a_reason(conn, settings, monkeypatch):
    monkeypatch.setattr(agents, "extract_rows", _bad_extractor(
        agents.extract_rows, "The undertaking is within the scope.", "depositary"))
    run = _stored_run(conn, settings)

    assert conn.execute("SELECT COUNT(*) FROM rows WHERE run_id = ?", (run["run_id"],)).fetchone()[0] == 6
    view = decisions.get_g1_view(conn, run)
    first = view["rows"][0]
    assert len(first["code_flags"]) == 2                          # one for each half
    assert "applicability" in first["code_flags"][0] and "role" in first["code_flags"][1]
    assert first["quote_check"]["passed"]                         # the quote itself is fine
    assert all(r["code_flags"] == [] for r in view["rows"][1:])   # the other rows are untouched
    assert view["summary"]["flags"] == 1                          # the checker's count is not changed

    # A code flag does not block approval the way a failed quote check does: the specialist can still
    # approve, but only with a written reason (see the flagged-needs-reason tests below).
    row_id = f"ROW-{run['run_id']}-1"
    _approve(conn, row_id, reason="Checked the source: the wording is fine")
    assert conn.execute("SELECT decision FROM row_decisions WHERE row_id = ?",
                        (row_id,)).fetchone()["decision"] == "approve"


# --- A flag from the code checks needs a written reason to approve, like a verifier flag ----------
# The flags are still worked out when needed, never stored (F-7): these tests also check that.

def _approve(conn, row_id, reason=None):
    return decisions.decide_row(conn, row_id=row_id, version=1, decision="approve",
                                business_day_rule="roll_forward", who_files="AIFM",
                                approve_reason=reason, reject_reason=None, actor="specialist-1")


def _counts(conn):
    return [conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            for t in ("row_decisions", "flags")]


@pytest.mark.parametrize("applicability, role", [
    ("The undertaking is within the scope.", None),        # only the applicability half is bad
    (None, "depositary"),                                  # only the role half is bad
    ("The undertaking is within the scope.", "depositary"),    # both
])
def test_t_flagged_needs_reason_approving_a_code_flagged_rule_needs_a_reason(
        conn, settings, monkeypatch, applicability, role):
    monkeypatch.setattr(agents, "extract_rows",
                        _bad_extractor(agents.extract_rows, applicability, role))
    run = _stored_run(conn, settings)
    row_id = f"ROW-{run['run_id']}-1"
    assert decisions.get_g1_view(conn, run)["rows"][0]["code_flags"]      # it is code-flagged
    assert conn.execute("SELECT COUNT(*) FROM flags WHERE row_id = ?", (row_id,)).fetchone()[0] == 0

    before = _counts(conn)
    audits = conn.execute("SELECT COUNT(*) FROM audit_log WHERE event_type = 'refusal'").fetchone()[0]
    for blank in (None, "", "   "):                         # none, empty, or only spaces
        with pytest.raises(Refused) as caught:
            _approve(conn, row_id, reason=blank)
        assert caught.value.refusal.code == "REASON_REQUIRED"
        assert caught.value.refusal.anchor == "row-1"
        # Neutral wording (ux.md, #313): true whether the AI checker or the code checks flagged it.
        assert caught.value.refusal.sentence == ("This rule was flagged by a check. Write a reason "
                                                 "to approve it despite the flag.")
    assert _counts(conn) == before                          # nothing stored: no decision, no flag
    assert conn.execute("SELECT COUNT(*) FROM audit_log WHERE event_type = 'refusal'"
                        ).fetchone()[0] == audits + 3       # each refusal audited once

    _approve(conn, row_id, reason="  Checked the source: the wording is fine ")
    stored = conn.execute("SELECT decision, reason FROM row_decisions WHERE row_id = ?",
                          (row_id,)).fetchone()
    assert (stored["decision"], stored["reason"]) == ("approve", "Checked the source: the wording is fine")
    assert _counts(conn) == [before[0] + 1, before[1]]      # still no flag row stored (F-7)


def test_t_flagged_needs_reason_rejecting_a_code_flagged_rule_is_unchanged(conn, settings, monkeypatch):
    monkeypatch.setattr(agents, "extract_rows", _bad_extractor(
        agents.extract_rows, "The undertaking is within the scope.", "depositary"))
    run = _stored_run(conn, settings)
    row_id = f"ROW-{run['run_id']}-1"
    decisions.decide_row(conn, row_id=row_id, version=1, decision="reject", business_day_rule=None,
                         who_files=None, approve_reason=None, reject_reason="Wrong wording",
                         actor="specialist-1")
    assert conn.execute("SELECT decision FROM row_decisions WHERE row_id = ?",
                        (row_id,)).fetchone()["decision"] == "reject"


def test_t_unflagged_unchanged_a_clean_rule_still_approves_without_a_reason(conn, settings):
    run = _stored_run(conn, settings)
    view = decisions.get_g1_view(conn, run)
    clean = view["rows"][0]
    assert clean["code_flags"] == [] and not clean["has_flag"]            # no flag of either kind
    row_id = clean["row_id"]
    _approve(conn, row_id)                                  # no reason given
    stored = conn.execute("SELECT decision, reason FROM row_decisions WHERE row_id = ?",
                          (row_id,)).fetchone()
    assert (stored["decision"], stored["reason"]) == ("approve", None)


def test_t_unflagged_unchanged_the_verifier_flagged_rule_still_needs_a_reason(conn, settings):
    run = _stored_run(conn, settings)
    row_id = f"ROW-{run['run_id']}-3"                       # the stand-in's one verifier flag
    assert decisions.get_g1_view(conn, run)["rows"][2]["code_flags"] == []   # not a code flag
    with pytest.raises(Refused) as caught:
        _approve(conn, row_id)
    assert caught.value.refusal.code == "REASON_REQUIRED"
    _approve(conn, row_id, reason="The source is the later one")


def test_the_page_says_so_and_a_clean_row_shows_nothing_new(conn, settings, specialist_client, monkeypatch):
    monkeypatch.setattr(agents, "extract_rows", _bad_extractor(
        agents.extract_rows, "The undertaking is within the scope.", "depositary"))
    run = _stored_run(conn, settings)
    page = specialist_client.get(f"/specialist/runs/{run['run_id']}/g1")
    assert page.status_code == 200
    assert page.text.count("Checked by code") == 2                # two flags, on one rule
    assert "word for word" in page.text


# The page must ask for a reason exactly when the server will (decide_row): for an AI-checker flag
# OR an H-115 code flag. In the stand-in run, rule 3 carries the one AI flag. Only one review can be
# active at a time, so each case gets its own test.
REASON_BOX = 'name="approve_reason"'


def test_t_reason_box_an_unflagged_rule_has_no_reason_box(conn, settings, specialist_client):
    run = _stored_run(conn, settings)
    view = decisions.get_g1_view(conn, run)
    assert [r["has_flag"] for r in view["rows"]] == [False, False, True, False, False, False]
    page = specialist_client.get(f"/specialist/runs/{run['run_id']}/g1")
    assert page.status_code == 200
    assert page.text.count(REASON_BOX) == 1               # rule 3 only (the AI flag); no others


def test_t_reason_box_a_code_only_flagged_rule_shows_the_reason_box(
        conn, settings, specialist_client, monkeypatch):
    # Rule 1 is flagged by the code checks only (no AI flag stored for it).
    monkeypatch.setattr(agents, "extract_rows", _bad_extractor(
        agents.extract_rows, "The undertaking is within the scope.", "depositary"))
    run = _stored_run(conn, settings)
    row_id = f"ROW-{run['run_id']}-1"
    assert conn.execute("SELECT COUNT(*) FROM flags WHERE row_id = ?", (row_id,)).fetchone()[0] == 0
    view = decisions.get_g1_view(conn, run)
    assert [r["has_flag"] for r in view["rows"]] == [True, False, True, False, False, False]
    assert view["rows"][0]["flags"] == [] and view["rows"][0]["code_flags"]   # code-only
    assert view["summary"]["flags"] == 1                  # the "Checker flags" tile is AI-only
    page = specialist_client.get(f"/specialist/runs/{run['run_id']}/g1")
    assert page.text.count(REASON_BOX) == 2               # rule 1 (code) and rule 3 (AI), no more
    assert conn.execute("SELECT COUNT(*) FROM flags WHERE row_id = ?", (row_id,)).fetchone()[0] == 0


def test_the_demo_row_is_not_checked(conn, settings):
    """The planted demo row is code's, not a model's: no copy checks (like the extractor guardrail)."""
    run = _stored_run(conn, settings, demo=True)
    view = decisions.get_g1_view(conn, run)
    demo = [r for r in view["rows"] if r["origin"] == "demo"]
    assert len(demo) == 1 and demo[0]["code_flags"] == []
