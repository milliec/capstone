"""CR-006's before-and-after test (AM T-08): the verifier leaves every row exactly as it was (H-118, SEC-010).

The SAD (CR-006): "The verifier returns flags only and has no way to write row fields. A test compares
each row before and after verification." EC-015 asks for row fields "identical before and after
verification".

Where "before" and "after" are: the verifier runs inside stage A, on rows held in memory, and stage A
stores its rows only when the whole stage ends, all or nothing (rule 9, stage_store). So a row is not
in the database yet when the verifier sees it. The test compares at two levels:
  1. Around every verifier call: a copy of the row taken just before the call equals the row just after.
  2. End to end: the rows stage A stored equal, field by field, what the extractor wrote (and the
     planted demo row, as code wrote it). Nothing between extraction and storing changed a field.
The one stand-in flag (rule 3) says the row and another source disagree, so a verifier that "acted"
on its own flag would show up here. Stand-in agents; no model call.
"""

import copy
import json

import pytest

from backend.db.connection import connect, init_db
from backend.runtime import agents, stages
from tests import flow

# Every field a row has (backend/domain/schemas.py `Row`, as the `rows` table stores it).
ROW_FIELDS = ("source_paragraph_id", "obligation_name", "frequency", "anchor", "offset",
              "recipient_code", "responsible_role", "applicability_rule", "business_day_rule", "quote")


@pytest.fixture
def watched(monkeypatch):
    """Spies on the extractor and the verifier: each calls the real function and records what it saw."""
    seen = {"extracted": [], "verifier_calls": []}
    real_extract, real_check = agents.extract_rows, agents.check_conflicts

    def extract_rows(*args, **kwargs):
        rows = real_extract(*args, **kwargs)
        seen["extracted"] += [r.model_dump() for r in rows]
        return rows

    def check_conflicts(settings, *, row, **kwargs):
        before = copy.deepcopy(row)                      # the row exactly as the verifier is given it
        flags = real_check(settings, row=row, **kwargs)
        seen["verifier_calls"].append({"before": before, "after": copy.deepcopy(row), "flags": flags})
        return flags

    monkeypatch.setattr(agents, "extract_rows", extract_rows)
    monkeypatch.setattr(agents, "check_conflicts", check_conflicts)
    return seen


def _stored_rows(conn, run_id):
    """The run's stored rows, in row order (ROW-run-1, -2, ...), with `offset` read back from its JSON text."""
    columns = ", ".join(f'"{f}"' for f in ROW_FIELDS)    # quoted: "offset" is an SQL keyword
    rows = conn.execute(f"SELECT row_id, version, {columns} FROM rows WHERE run_id = ?",
                        (run_id,)).fetchall()
    rows = sorted(rows, key=lambda r: stages._row_n(r[0]))
    return [{"row_id": r[0], "version": r[1],
             **{f: (json.loads(v) if f == "offset" else v) for f, v in zip(ROW_FIELDS, r[2:])}}
            for r in rows]


def test_the_verifier_leaves_every_row_exactly_as_it_was(settings, watched):
    init_db(settings.database_path)
    conn = connect(settings.database_path)
    run_id = flow.start_to_g1(conn, settings, demo=True)  # the demo row too: the verifier checks it as well
    calls = watched["verifier_calls"]
    stored = _stored_rows(conn, run_id)
    conn.close()

    # The verifier saw every row once (6 model rows + the demo row), and it did flag something.
    assert len(calls) == len(stored) == len(flow.RULES) + 1
    assert any(c["flags"] for c in calls), "no flag raised: the test would prove nothing about acting on one"

    # 1. Around each call: the row after verification is identical to the row before it.
    for c in calls:
        assert c["after"] == c["before"], f"the verifier changed {c['before']['row_id']}"

    # 2. End to end: every stored field equals what the extractor (or code, for the demo row) wrote,
    #    and no row was given a new version.
    written = watched["extracted"] + [stages._demo_row()]
    assert len(written) == len(stored)
    for wrote, kept in zip(written, stored):
        for field in ROW_FIELDS:
            assert kept[field] == wrote[field], f"{kept['row_id']}.{field} changed between extraction and storing"
        assert kept["version"] == 1, f"{kept['row_id']} was given a new version"
