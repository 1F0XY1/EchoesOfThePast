"""Compare what the scripted player stand-in did in the same seed across versions (T38). Read-only.

Usage (from the repo root):
    python tools/scoring/check_standin.py Saved/AILogs/TEST2_*_20261223-17*.csv
    python tools/scoring/check_standin.py --batch 20261223-170117 Saved/AILogs

Positional arguments are log files or folders (every *.csv in a folder is read).
Files without PLAYER_ACTION rows are ignored. --batch keeps only the logs of one
batch (batch= of the SCENARIO setup row): use it when a folder holds runs of the
same seed on different versions of a map. Never changes a log. Prints a report;
with --out FILE it also writes the report to a NEW file and refuses to overwrite.

Logs are grouped by scenario and seed. Within a group the PLAYER_ACTION rows are
compared up to the start of the first Attack action. After that the fight decides
what happens, so the runs may differ. Aborted runs (V7) and logs without RUN_END
(V1) are listed and skipped. Per group:
- the actions must be the same, in the same order: act, kind and result;
- start time (time_s) and end position (x, y) of each action are printed side by
  side with the largest difference between any two files.
MATCH: same actions, all differences within the tolerances. DIFF: anything else.
SINGLE: only one file, nothing to compare. Exit code 1 if a group is DIFF.

--tol-time (s) and --tol-pos (cm) are test tolerances for the harness: movement
depends on the frame rate, so two runs are never exactly equal. They are NOT
evaluation limits.
"""
import argparse
import csv
import glob
import os
import sys


def parse_detail(detail):
    out = {}
    for part in (detail or "").split(";"):
        if part:
            k, _, v = part.partition("=")
            out[k] = v
    return out


def read_log(path):
    """-> dict with the group key and the actions before the first attack, or None."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows or not any(r.get("record") == "PLAYER_ACTION" for r in rows):
        return None
    setup = next((parse_detail(r["detail"]) for r in rows if r["record"] == "SCENARIO"
                  and (r["detail"] or "").split(";")[0] == "setup"), {})
    end = parse_detail(rows[-1]["detail"]) if rows[-1]["record"] == "RUN_END" else None
    actions = []
    for r in rows:
        if r["record"] != "PLAYER_ACTION":
            continue
        d = parse_detail(r["detail"])
        if d.get("phase") == "start":
            if d.get("act") == "Attack":
                break
            actions.append({"act": d.get("act"), "kind": d.get("kind"), "result": "(open)",
                            "start": float(r["time_s"]), "x": None, "y": None})
        elif d.get("phase") == "end" and actions:
            actions[-1].update(result=d.get("result"), x=float(d["x"]), y=float(d["y"]))
    return {"path": path, "name": os.path.basename(path), "scenario": rows[0]["scenario"],
            "version": rows[0]["version"], "seed": rows[0]["seed"], "setup": setup,
            "end": end.get("reason") if end is not None else None, "actions": actions}


def collect(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            files += sorted(glob.glob(os.path.join(p, "*.csv")))
        else:
            files += sorted(glob.glob(p)) or [p]
    return files


def compare(key, logs, tol_time, tol_pos, out):
    """Report one group. -> 1 if it is a DIFF, else 0."""
    scenario, seed = key
    title = f"{scenario} seed {seed}: {len(logs)} files ({', '.join(g['version'] for g in logs)})"
    seqs = [[(a["act"], a["kind"], a["result"]) for a in g["actions"]] for g in logs]
    if len(logs) == 1:
        out.append(f"SINGLE {title}: {logs[0]['name']}")
        return 0
    problems, lines = [], []
    if any(s != seqs[0] for s in seqs):
        problems.append("different actions")
        for g, s in zip(logs, seqs):
            lines.append(f"  {g['name']}: " + ", ".join(f"{k} {a} {r}" for a, k, r in s))
    else:
        for n, (act, kind, result) in enumerate(seqs[0]):
            acts = [g["actions"][n] for g in logs]
            starts = [a["start"] for a in acts]
            dt = max(starts) - min(starts)
            text = (f"  {kind} {act} {result}: start " + " / ".join(f"{t:.3f}" for t in starts)
                    + f" s (largest difference {dt:.3f} s)")
            if dt > tol_time:
                problems.append(f"{kind} start differs by {dt:.3f} s")
            if all(a["x"] is not None for a in acts):
                pts = [(a["x"], a["y"]) for a in acts]
                dp = max(((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** 0.5 for p in pts for q in pts)
                text += ("; end " + " / ".join(f"({x:g},{y:g})" for x, y in pts)
                         + f" (largest difference {dp:.1f} cm)")
                if dp > tol_pos:
                    problems.append(f"{kind} end position differs by {dp:.1f} cm")
            lines.append(text)
        if not seqs[0]:
            problems.append("no action before the first attack")
    out.append(f"{'DIFF' if problems else 'MATCH'} {title}"
               + (": " + "; ".join(problems) if problems else ""))
    out += lines
    return 1 if problems else 0


def main():
    p = argparse.ArgumentParser(description="Compare the player stand-in across versions (T38).")
    p.add_argument("logs", nargs="+", help="log files or folders")
    p.add_argument("--batch", help="only the logs of this batch id")
    p.add_argument("--tol-time", type=float, default=0.25,
                   help="test tolerance for start times in s (default 0.25; not an evaluation limit)")
    p.add_argument("--tol-pos", type=float, default=20.0,
                   help="test tolerance for end positions in cm (default 20; not an evaluation limit)")
    p.add_argument("--out", help="write the report to this NEW file")
    a = p.parse_args()
    if a.out and os.path.exists(a.out):
        sys.exit(f"{a.out} exists; not overwriting it")
    out = [f"Test tolerances: start time {a.tol_time:g} s, end position {a.tol_pos:g} cm"]
    groups = {}
    for path in collect(a.logs):
        g = read_log(path)
        if g is None or (a.batch and g["setup"].get("batch") != a.batch):
            continue
        if g["end"] in (None, "aborted"):
            out.append(f"SKIPPED {g['name']}: " + ("no RUN_END (V1)" if g["end"] is None
                                                   else "aborted (V7)"))
            continue
        groups.setdefault((g["scenario"], g["seed"]), []).append(g)
    bad = 0
    for key in sorted(groups):
        bad += compare(key, sorted(groups[key], key=lambda g: (g["version"], g["name"])),
                       a.tol_time, a.tol_pos, out)
    compared = sum(len(v) > 1 for v in groups.values())
    if not compared:
        out.append("RESULT: NOTHING COMPARED")
        bad = bad or 1
    else:
        out.append(f"RESULT: {'DIFF' if bad else 'OK'} ({compared} groups compared, {bad} differ)")
    text = "\n".join(out)
    print(text)
    if a.out:
        with open(a.out, "x", encoding="utf-8") as f:
            f.write(text + "\n")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
