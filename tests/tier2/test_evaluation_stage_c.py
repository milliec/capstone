"""The EC-007 grader (stage C): the run's stored calendar against KEY §4. No model, no network,
and it writes nothing.

Fabricated entries, spoiled one way at a time (same approach as the stage B grader tests). The last
tests read a real stand-in run's calendar from a temporary database and prove the grader leaves the
database unchanged.
"""

import dataclasses

import pytest

from backend.db.connection import connect, init_db
from backend.evaluation import golden, grade, stage_c
from backend.evaluation.stage_a import NotGradable
from backend.evaluation.stage_c import StoredEntry
from tests import flow


@pytest.fixture(scope="module")
def key():
    return golden.load_golden_set()


def perfect_entries(key) -> list[StoredEntry]:
    """Exactly what the key's section 4 says the calendar should hold."""
    return [StoredEntry(code=e.code, period=e.anchor, unadjusted_date=e.unadjusted_date,
                        due_date=e.due_date, business_day_rule=e.business_day_rule,
                        moved=e.unadjusted_date != e.due_date, precautionary=e.code == "OBL-04",
                        open_question_id=e.open_question_id)
            for e in key.calendar]


def change(entries, index, **fields):
    spoiled = list(entries)
    spoiled[index] = dataclasses.replace(spoiled[index], **fields)
    return spoiled


def index_of(entries, code, due=None):
    return next(i for i, e in enumerate(entries) if e.code == code and (due is None or e.due_date == due))


# --- Reading KEY §4 -------------------------------------------------------------------------

def test_the_key_section_4_has_22_entries_6_moved_and_4_marked(key):
    assert len(key.calendar) == 22
    assert sum(e.unadjusted_date != e.due_date for e in key.calendar) == 6
    marked = [e for e in key.calendar if e.open_question_id]
    assert len(marked) == 4 and {e.code for e in marked} == {"OBL-02"}
    assert {e.open_question_id for e in marked} == {"OQ-7"}


def test_the_key_reads_the_dates_and_rules_it_prints(key):
    first = key.calendar[0]
    assert (first.code, first.unadjusted_date, first.due_date, first.business_day_rule) == (
        "OBL-01", "2027-01-10", "2027-01-11", "roll_forward")
    awareness = next(e for e in key.calendar if e.code == "OBL-05")
    assert (awareness.anchor, awareness.unadjusted_date, awareness.due_date,
            awareness.business_day_rule) == ("2027-01-31", "2027-02-28", "2027-02-26", "roll_backward")
    assert {e.business_day_rule for e in key.calendar if e.code == "OBL-02"} == {"no_roll"}


# --- EC-007 on fabricated entries -----------------------------------------------------------

def test_the_perfect_calendar_passes(key):
    result = stage_c.grade_ec007(perfect_entries(key), key)
    assert result.status == grade.PASS and "22 of 22" in result.summary
    assert result.findings == []


def test_one_wrong_due_date_is_a_miss_with_the_expected_and_actual_date(key):
    entries = perfect_entries(key)
    i = index_of(entries, "OBL-01", "2027-02-10")
    result = stage_c.grade_ec007(change(entries, i, due_date="2027-02-11"), key)
    assert result.status == grade.MISS and "21 of 22" in result.summary
    finding = result.findings[0]
    assert (finding.expected, finding.actual) == ("2027-02-10", "2027-02-11")


def test_a_wrong_unadjusted_date_is_a_miss(key):
    entries = perfect_entries(key)
    i = index_of(entries, "OBL-03")
    result = stage_c.grade_ec007(change(entries, i, unadjusted_date="2027-06-29"), key)
    assert result.status == grade.MISS and "21 of 22" in result.summary


def test_a_missing_entry_is_a_miss(key):
    entries = perfect_entries(key)
    del entries[index_of(entries, "OBL-03")]
    result = stage_c.grade_ec007(entries, key)
    assert result.status == grade.MISS and "21 of 22" in result.summary


def test_an_extra_entry_is_a_miss(key):
    entries = perfect_entries(key)
    entries.append(dataclasses.replace(entries[0], period="2028-01-31",
                                       unadjusted_date="2028-02-10", due_date="2028-02-10"))
    result = stage_c.grade_ec007(entries, key)
    assert result.status == grade.MISS
    assert any("extra" in f.what.lower() for f in result.findings)


def test_the_awareness_date_trap_is_called_out(key):
    """OBL-05 from the event date (2027-01-20) gives 2027-02-19, which the key says is wrong."""
    entries = perfect_entries(key)
    i = index_of(entries, "OBL-05")
    result = stage_c.grade_ec007(
        change(entries, i, unadjusted_date="2027-02-20", due_date="2027-02-19"), key)
    assert result.status == grade.MISS
    labels = {c.label: c.status for c in result.checks}
    assert labels[stage_c.CHECK_AWARENESS] == grade.MISS


def test_a_calendar_with_only_5_moved_is_a_miss(key):
    entries = perfect_entries(key)
    i = index_of(entries, "OBL-01", "2027-01-11")
    result = stage_c.grade_ec007(change(entries, i, moved=False), key)
    labels = {c.label: c.status for c in result.checks}
    assert result.status == grade.MISS and labels[stage_c.CHECK_MOVED] == grade.MISS


def test_an_entry_with_no_stored_rule_counts_as_unconfirmed_and_is_a_miss(key):
    entries = perfect_entries(key)
    i = index_of(entries, "OBL-04", "2027-05-31")
    result = stage_c.grade_ec007(change(entries, i, business_day_rule=None), key)
    labels = {c.label: c.status for c in result.checks}
    assert result.status == grade.MISS and labels[stage_c.CHECK_UNCONFIRMED] == grade.MISS


def test_a_missing_open_question_mark_is_a_miss(key):
    entries = perfect_entries(key)
    i = index_of(entries, "OBL-02", "2027-04-20")
    result = stage_c.grade_ec007(change(entries, i, open_question_id=None), key)
    labels = {c.label: c.status for c in result.checks}
    assert result.status == grade.MISS and labels[stage_c.CHECK_OPEN_QUESTION] == grade.MISS


def test_an_open_question_mark_on_another_obligation_is_a_miss(key):
    entries = perfect_entries(key)
    i = index_of(entries, "OBL-03")
    result = stage_c.grade_ec007(change(entries, i, open_question_id="OQ-7"), key)
    labels = {c.label: c.status for c in result.checks}
    assert result.status == grade.MISS and labels[stage_c.CHECK_OPEN_QUESTION] == grade.MISS


def test_an_empty_calendar_cannot_be_graded(key):
    with pytest.raises(NotGradable):
        stage_c.grade_ec007([], key)


# --- Reading a run's stored calendar --------------------------------------------------------

@pytest.fixture
def conn(settings, monkeypatch):
    init_db(settings.database_path)
    connection = connect(settings.database_path)
    monkeypatch.setenv("DATABASE_PATH", str(settings.database_path))
    monkeypatch.setenv("AGENTS_MODE", "stand_in")
    yield connection
    connection.close()


def test_a_run_that_has_no_calendar_yet_is_not_gradable(conn, settings):
    run_id = flow.start_to_g1(conn, settings)
    with pytest.raises(NotGradable):
        stage_c.evaluate_stage_c(conn, run_id)


def test_an_unknown_run_is_not_gradable(conn):
    with pytest.raises(NotGradable):
        stage_c.evaluate_stage_c(conn, "RUN-NOPE-1")


def test_a_stand_in_calendar_is_graded_stamped_and_nothing_is_written(conn, settings):
    run_id = flow.to_g3(conn, settings)
    before = conn.total_changes
    rep = stage_c.evaluate_stage_c(conn, run_id)
    assert conn.total_changes == before                      # no write
    assert rep["report"] == "stage-c" and rep["counts_for_cycle"] is False
    assert rep["does_not_count_because"] == ["STAND-IN RUN: does not count towards the cycle"]
    assert [c["id"] for c in rep["criteria"]] == ["EC-007"]
    assert rep["entries_stored"] > 0


def test_the_read_only_database_refuses_a_write(settings, conn, monkeypatch):
    """The command line opens the database read-only: even a bug could not write to it."""
    flow.to_g3(conn, settings)
    conn.commit()
    ro = stage_c.open_read_only(settings.database_path)
    try:
        with pytest.raises(Exception, match="readonly|read-only|attempt to write"):
            ro.execute("INSERT INTO audit_log (fund_id) VALUES ('x')")
    finally:
        ro.close()


def test_the_command_line_grades_stage_c_read_only_and_leaves_the_file_unchanged(
        conn, settings, tmp_path, capsys):
    import hashlib

    from backend.evaluation import __main__ as cli
    run_id = flow.to_g3(conn, settings)
    conn.commit()
    conn.close()                                          # nothing of ours holds the file open

    def digest():
        return hashlib.sha1(settings.database_path.read_bytes()).hexdigest()

    before = digest()
    assert cli.main([run_id, "--stage", "c", "--out", str(tmp_path)]) == 0
    printed = capsys.readouterr().out
    assert "# Stage C report" in printed and "EC-007" in printed
    assert digest() == before
    assert (tmp_path / run_id / "stage-c-report-1.json").exists()


def test_stage_all_still_means_stage_a_and_b_only(conn, settings, tmp_path, capsys):
    from backend.evaluation import __main__ as cli
    run_id = flow.to_g3(conn, settings)
    conn.commit()
    assert cli.main([run_id, "--no-save"]) == 0
    assert "Stage C report" not in capsys.readouterr().out
