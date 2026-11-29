"""Check one or more raw AI event logs (T21). Read-only.

Usage (from the repo root):
    python tools/scoring/check_ailog.py Saved/AILogs/<file>.csv [more files]

Reads columns by header name, never by position. Checks names against the
CSV tables the Data Tables are imported from (docs/design/Tables/), so a
renamed enum value shows up as an error. Never changes the log. Prints a
report; with --report FILE it also writes the report to a NEW file and
refuses to overwrite an existing one.
"""
import argparse
import csv
import os
import sys

REQUIRED = ["time_s", "seq", "run_id", "scenario", "version", "seed", "record",
            "npc_id", "role", "event", "priority", "from_state", "to_state",
            "target_id", "detail", "ai_ms", "fps"]
# Values of E_LogRecord (T21). Add new ones here when a later task adds them.
RECORDS = {"RUN_START", "RUN_END", "PARAMS", "PERCEPTION", "NOTE",
           "EVENT_POSTED", "EVENT_ACCEPTED", "EVENT_QUEUED", "EVENT_EXPIRED",
           "EVENT_PREEMPTED", "STATE_CHANGE", "ILLEGAL_TRANSITION", "EVENT_CLEARED"}
ROLES = {"Defender", "Ally", "Commander", "TestDummy"}


def table_names(path, columns):
    names = set()
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            for c in columns:
                names.add(row[c].strip())
    return names


def check(path, events, states):
    errors, warnings = [], []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            return [f"header is missing columns: {missing}"], [], 0
        rows = list(reader)
    if not rows:
        return ["no rows after the header"], [], 0
    if rows[0]["record"] != "RUN_START":
        errors.append(f"first row is {rows[0]['record']!r}, not RUN_START")
    if rows[-1]["record"] != "RUN_END":
        warnings.append("last row is not RUN_END (run stopped early or crashed?)")
    run_ids = {r["run_id"] for r in rows}
    if len(run_ids) != 1:
        errors.append(f"more than one run_id in the file: {sorted(run_ids)}")
    prev_seq, prev_t = None, None
    for i, r in enumerate(rows, start=2):  # line 1 is the header
        where = f"line {i}"
        if len(r) != len(REQUIRED) or None in r:
            errors.append(f"{where}: wrong number of cells (a comma in detail?)")
            continue
        try:
            seq = int(r["seq"])
            t = float(r["time_s"])
        except ValueError:
            errors.append(f"{where}: seq or time_s is not a number")
            continue
        if prev_seq is not None and seq != prev_seq + 1:
            errors.append(f"{where}: seq jumps from {prev_seq} to {seq}")
        if prev_t is not None and t < prev_t:
            errors.append(f"{where}: time_s goes backwards")
        prev_seq, prev_t = seq, t
        if r["record"] not in RECORDS:
            errors.append(f"{where}: unknown record {r['record']!r}")
        if r["event"] and r["event"] not in events:
            errors.append(f"{where}: unknown event {r['event']!r}")
        if r["event"] and not r["priority"]:
            errors.append(f"{where}: event without priority")
        for c in ("from_state", "to_state"):
            if r[c] and r[c] not in states:
                errors.append(f"{where}: unknown {c} {r[c]!r}")
        if r["role"] and r["role"] not in ROLES:
            errors.append(f"{where}: unknown role {r['role']!r}")
        if r["record"] in ("STATE_CHANGE", "ILLEGAL_TRANSITION") and not (r["from_state"] and r["to_state"]):
            errors.append(f"{where}: {r['record']} without from_state/to_state")
    return errors, warnings, len(rows)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("logs", nargs="+")
    p.add_argument("--tables", default=os.path.join("docs", "design", "Tables"))
    p.add_argument("--report", help="write the report to this NEW file")
    a = p.parse_args()
    events = table_names(os.path.join(a.tables, "DT_EventPriority.csv"), ["---"])
    states = table_names(os.path.join(a.tables, "DT_AllowedTransitions.csv"), ["From", "To"])
    lines, failed = [], 0
    for path in a.logs:
        errors, warnings, n = check(path, events, states)
        status = "OK" if not errors else "ERRORS"
        failed += bool(errors)
        lines.append(f"{path}: {status}, {n} rows")
        lines += [f"  ERROR {e}" for e in errors[:50]]
        lines += [f"  WARNING {w}" for w in warnings]
    text = "\n".join(lines)
    print(text)
    if a.report:
        if os.path.exists(a.report):
            sys.exit(f"{a.report} exists; not overwriting it")
        with open(a.report, "x", encoding="utf-8") as f:
            f.write(text + "\n")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
