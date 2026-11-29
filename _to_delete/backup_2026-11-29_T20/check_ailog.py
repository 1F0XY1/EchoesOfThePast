"""Check one or more raw AI event logs (T21, state checks added in T19). Read-only.

Usage (from the repo root):
    python tools/scoring/check_ailog.py Saved/AILogs/<file>.csv [more files]

Reads columns by header name, never by position. Checks names against the
CSV tables the Data Tables are imported from (docs/design/Tables/), so a
renamed enum value shows up as an error. Never changes the log. Prints a
report; with --report FILE it also writes the report to a NEW file and
refuses to overwrite an existing one.

State checks (T19, FR2), per NPC:
- STATE_INIT has to_state and no from_state; at most one per NPC.
- every STATE_CHANGE pair From_To is a row of DT_AllowedTransitions;
- every STATE_CHANGE starts where the NPC's previous state row ended;
- an ILLEGAL_TRANSITION pair is NOT a row of DT_AllowedTransitions
  (otherwise the guard refused a legal change).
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
           "EVENT_PREEMPTED", "STATE_CHANGE", "ILLEGAL_TRANSITION", "EVENT_CLEARED",
           "STATE_INIT"}
ROLES = {"Defender", "Ally", "Commander", "TestDummy"}


def table_names(path, columns):
    names = set()
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            for c in columns:
                names.add(row[c].strip())
    return names


def table_pairs(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {(row["From"].strip(), row["To"].strip()) for row in csv.DictReader(f)}


def check(path, events, states, allowed):
    errors, warnings = [], []
    counts = {"STATE_INIT": 0, "STATE_CHANGE": 0, "ILLEGAL_TRANSITION": 0}
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            return [f"header is missing columns: {missing}"], [], 0, counts
        rows = list(reader)
    if not rows:
        return ["no rows after the header"], [], 0, counts
    if rows[0]["record"] != "RUN_START":
        errors.append(f"first row is {rows[0]['record']!r}, not RUN_START")
    if rows[-1]["record"] != "RUN_END":
        warnings.append("last row is not RUN_END (run stopped early or crashed?)")
    run_ids = {r["run_id"] for r in rows}
    if len(run_ids) != 1:
        errors.append(f"more than one run_id in the file: {sorted(run_ids)}")
    prev_seq, prev_t = None, None
    current = {}  # npc_id -> last state written by STATE_INIT or STATE_CHANGE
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
        rec = r["record"]
        if rec not in RECORDS:
            errors.append(f"{where}: unknown record {rec!r}")
        if r["event"] and r["event"] not in events:
            errors.append(f"{where}: unknown event {r['event']!r}")
        if r["event"] and not r["priority"]:
            errors.append(f"{where}: event without priority")
        for c in ("from_state", "to_state"):
            if r[c] and r[c] not in states:
                errors.append(f"{where}: unknown {c} {r[c]!r}")
        if r["role"] and r["role"] not in ROLES:
            errors.append(f"{where}: unknown role {r['role']!r}")

        # State checks (T19)
        npc, frm, to = r["npc_id"], r["from_state"], r["to_state"]
        if rec in counts:
            counts[rec] += 1
        if rec == "STATE_INIT":
            if not npc or not to or frm:
                errors.append(f"{where}: STATE_INIT needs npc_id and to_state, and no from_state")
            elif npc in current:
                errors.append(f"{where}: second STATE_INIT for {npc}")
            else:
                current[npc] = to
        elif rec in ("STATE_CHANGE", "ILLEGAL_TRANSITION"):
            if not (frm and to):
                errors.append(f"{where}: {rec} without from_state/to_state")
                continue
            if not npc:
                errors.append(f"{where}: {rec} without npc_id")
                continue
            if npc not in current:
                warnings.append(f"{where}: {rec} for {npc} before its STATE_INIT")
            elif frm != current[npc]:
                errors.append(f"{where}: {npc} {rec} from {frm}, but its last state was {current[npc]}")
            if rec == "STATE_CHANGE":
                if (frm, to) not in allowed:
                    errors.append(f"{where}: {npc} {frm} > {to} is not in DT_AllowedTransitions")
                current[npc] = to
            elif (frm, to) in allowed:
                errors.append(f"{where}: {npc} ILLEGAL_TRANSITION {frm} > {to} is an allowed row")
    return errors, warnings, len(rows), counts


def main():
    p = argparse.ArgumentParser()
    p.add_argument("logs", nargs="+")
    p.add_argument("--tables", default=os.path.join("docs", "design", "Tables"))
    p.add_argument("--report", help="write the report to this NEW file")
    a = p.parse_args()
    events = table_names(os.path.join(a.tables, "DT_EventPriority.csv"), ["---"])
    trans = os.path.join(a.tables, "DT_AllowedTransitions.csv")
    states = table_names(trans, ["From", "To"])
    allowed = table_pairs(trans)
    lines, failed = [], 0
    for path in a.logs:
        errors, warnings, n, counts = check(path, events, states, allowed)
        status = "OK" if not errors else "ERRORS"
        failed += bool(errors)
        lines.append(f"{path}: {status}, {n} rows, {counts['STATE_INIT']} STATE_INIT, "
                     f"{counts['STATE_CHANGE']} STATE_CHANGE, {counts['ILLEGAL_TRANSITION']} ILLEGAL_TRANSITION")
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
