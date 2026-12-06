"""Grade a finished run's calendar against KEY §4 (EC-007), read from the database.

Same approach as stage A and B (operator decision, 2026-12-06): the app makes the run; this only
reads it. It starts no run, calls no model and writes nothing. The command line opens the database
read-only (`open_read_only`), so even a bug here could not change it.

Why it exists: the date engine is already covered by a Tier 1 test on the key's inputs. That test
does not show that a REAL run's stored calendar (after the extractor's rows, the scripted decisions
and the date engine) holds the key's 22 entries. This grades the stored calendar itself.

EC-007 (sad.md §9) asks for: 22 of 22 entries with exact dates; 6 moved off a weekend; 0 marked
"roll rule unconfirmed"; OBL-05 computed from the awareness date; the 4 OBL-02 entries (and only
those) carrying the open-question mark. Each is one check. A miss shows the expected and actual value.
"""

import sqlite3
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from backend.evaluation import golden
from backend.evaluation.grade import MISS, PASS, Check, Criterion, Finding, _criterion
from backend.evaluation.stage_a import NotGradable, cycle_stamp

CHECK_ENTRIES = "22 of 22 entries with exact dates (unadjusted date and due date)"
CHECK_MOVED = "6 entries moved off a weekend"
CHECK_UNCONFIRMED = '0 entries marked "roll rule unconfirmed" (no stored rule)'
CHECK_AWARENESS = "OBL-05 computed from the awareness date (2027-02-28, moved to 2027-02-26)"
CHECK_OPEN_QUESTION = "the 4 OBL-02 entries, and only those, carry the open-question mark"

NOT_IN_THIS_SLICE = (
    "EC-008 (the General Partner view shows no specialist-only mark) is a Tier 1 test, not read here",
    ("The dates of the key's calendar are the key's; the stored entries are the run's own, so a miss "
     "here can come from the extractor's rows, the scripted decisions or the date engine: the "
     "findings name the entry"),
    "EC-R1: this is ONE run; a criterion passes only on 3 of 3 consecutive runs of one commit",
)


@dataclass(frozen=True)
class StoredEntry:
    code: str                        # the key's OBL code, found through the entry's source paragraph
    period: str                      # the anchor date, or the event ID
    unadjusted_date: str | None
    due_date: str
    business_day_rule: str | None    # None = no rule stored: "roll rule unconfirmed"
    moved: bool
    precautionary: bool
    open_question_id: str | None


def open_read_only(database_path: Path) -> sqlite3.Connection:
    """Open the database so that it cannot be written to (SQLite's own read-only mode)."""
    conn = sqlite3.connect(f"file:{database_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def load_entries(conn: sqlite3.Connection, run_id: str, key: golden.GoldenSet) -> list[StoredEntry]:
    """The run's stored calendar entries. An entry on a paragraph the key does not use gets the code
    "(not in the key)", so it counts as extra."""
    entries = []
    for e in conn.execute(
            """SELECT e.*, r.source_paragraph_id FROM calendar_entries e
               JOIN calendar_versions c ON c.calendar_id = e.calendar_id
               JOIN rows r ON r.row_id = e.row_id
               WHERE c.run_id = ? ORDER BY e.due_date, e.rowid""", (run_id,)):
        g = key.row_for_paragraph(e["source_paragraph_id"])
        entries.append(StoredEntry(
            code=g.code if g else "(not in the key)", period=e["period"],
            unadjusted_date=e["unadjusted_date"], due_date=e["due_date"],
            business_day_rule=e["business_day_rule"], moved=bool(e["moved"]),
            precautionary=bool(e["precautionary"]), open_question_id=e["open_question_id"]))
    return entries


def _who(code: str, period: str) -> str:
    return f"{code} (anchor {period})"


def _entry_check(entries: list[StoredEntry], key: golden.GoldenSet):
    """Pair each key entry with a stored entry of the same code that has the same two dates. What is
    left over on either side is reported: a stored entry of the same code that differs shows the
    expected and actual dates; otherwise the key entry is missing or the stored one is extra."""
    def shape(item):
        return (item.code, item.unadjusted_date, item.due_date)

    still_wanted = Counter(shape(g) for g in key.calendar)    # key entries not yet found
    leftovers = []                                            # stored entries the key has no match for
    for e in entries:
        if still_wanted[shape(e)] > 0:
            still_wanted[shape(e)] -= 1
        else:
            leftovers.append(e)
    unmatched_key = []
    for g in key.calendar:
        if still_wanted[shape(g)] > 0:
            still_wanted[shape(g)] -= 1
            unmatched_key.append(g)
    findings = []
    for g in unmatched_key:
        near = next((e for e in leftovers if e.code == g.code), None)
        if near is None:
            findings.append(Finding(_who(g.code, g.anchor), "entry missing from the calendar",
                                    f"due {g.due_date}", "no entry"))
            continue
        leftovers.remove(near)
        if near.due_date != g.due_date:
            findings.append(Finding(_who(g.code, g.anchor), "calendar due date",
                                    g.due_date, str(near.due_date)))
        else:
            findings.append(Finding(_who(g.code, g.anchor), "date before the business-day rule",
                                    g.unadjusted_date, str(near.unadjusted_date)))
    for e in leftovers:
        findings.append(Finding(_who(e.code, e.period), "extra entry the key does not have",
                                "no entry", f"due {e.due_date}"))
    return len(key.calendar) - len(unmatched_key), findings


def grade_ec007(entries: list[StoredEntry], key: golden.GoldenSet) -> Criterion:
    """EC-007: the stored calendar against KEY §4. Raises NotGradable when there is no calendar."""
    if not entries:
        raise NotGradable("The run has no stored calendar entries: nothing to grade.")
    total = len(key.calendar)
    exact, findings = _entry_check(entries, key)
    checks = [Check(CHECK_ENTRIES, PASS if exact == total and len(entries) == total else MISS,
                    f"{exact} of {total} exact; {len(entries)} stored")]

    want_moved = sum(g.unadjusted_date != g.due_date for g in key.calendar)
    got_moved = sum(e.moved for e in entries)
    checks.append(Check(CHECK_MOVED, PASS if got_moved == want_moved else MISS,
                        f"{got_moved} moved; the key has {want_moved}"))
    if got_moved != want_moved:
        findings.append(Finding("the calendar", "entries moved off a weekend",
                                str(want_moved), str(got_moved)))

    unconfirmed = [e for e in entries if not e.business_day_rule]
    checks.append(Check(CHECK_UNCONFIRMED, PASS if not unconfirmed else MISS,
                        f"{len(unconfirmed)} with no stored rule"))
    findings += [Finding(_who(e.code, e.period), "business-day rule stored", "a rule", "none")
                 for e in unconfirmed]

    awareness = next(g for g in key.calendar if g.code == "OBL-05")
    stored_05 = [e for e in entries if e.code == "OBL-05"]
    right = [e for e in stored_05
             if (e.unadjusted_date, e.due_date) == (awareness.unadjusted_date, awareness.due_date)]
    ok_awareness = len(stored_05) == 1 and len(right) == 1
    checks.append(Check(CHECK_AWARENESS, PASS if ok_awareness else MISS,
                        f"{len(stored_05)} OBL-05 entry; due "
                        f"{', '.join(e.due_date for e in stored_05) or 'none'}"))

    want_marked = Counter((g.code, g.due_date) for g in key.calendar if g.open_question_id)
    got_marked = Counter((e.code, e.due_date) for e in entries if e.open_question_id)
    for who in sorted((want_marked - got_marked).keys()):
        findings.append(Finding(f"{who[0]} due {who[1]}", "open-question mark", "OQ-7", "no mark"))
    for who in sorted((got_marked - want_marked).keys()):
        findings.append(Finding(f"{who[0]} due {who[1]}", "open-question mark", "no mark",
                                "marked"))
    checks.append(Check(CHECK_OPEN_QUESTION, PASS if want_marked == got_marked else MISS,
                        f"{sum(got_marked.values())} marked; the key has "
                        f"{sum(want_marked.values())}"))

    summary = f"{exact} of {total} entries with exact dates; {got_moved} moved; " \
              f"{len(unconfirmed)} unconfirmed; {sum(got_marked.values())} open-question marks"
    return _criterion("EC-007", "Calendar dates",
                      "22 of 22 entries with exact dates; 6 moved off a weekend; 0 roll rule "
                      "unconfirmed; OBL-05 from the awareness date; the 4 OBL-02 entries carry the "
                      "open-question mark; per EC-R1", summary, checks, findings)


def evaluate_stage_c(conn: sqlite3.Connection, run_id: str, *, now: datetime | None = None) -> dict:
    """The stage C report for one run, as plain data (JSON-ready). Raises NotGradable."""
    run = conn.execute("SELECT * FROM runs WHERE run_id = ?", (run_id,)).fetchone()
    if run is None:
        raise NotGradable(f"There is no run {run_id}.")
    run = dict(run)
    key = golden.load_golden_set()
    entries = load_entries(conn, run_id, key)
    if not entries:
        raise NotGradable(f"Stage C has not stored a calendar for {run_id} (status "
                          f"{run['status']}, phase {run['phase']}): nothing to grade.")
    counts, reasons = cycle_stamp(run)
    criterion = grade_ec007(entries, key)
    return {
        "report": "stage-c",
        "generated_at": (now or datetime.now(UTC)).isoformat(timespec="seconds"),
        "run": {k: run[k] for k in ("run_id", "fund_id", "status", "phase", "agents_mode",
                                    "spend_activity", "demo_planted_row", "started_at")},
        "counts_for_cycle": counts,
        "does_not_count_because": reasons,
        "entries_stored": len(entries),
        "criteria": [{"id": criterion.id, "name": criterion.name, "threshold": criterion.threshold,
                      "status": criterion.status, "summary": criterion.summary,
                      "checks": [vars(c) for c in criterion.checks],
                      "findings": [vars(f) for f in criterion.findings],
                      "notes": list(criterion.notes)}],
        "not_in_this_slice": list(NOT_IN_THIS_SLICE),
    }
