"""Check seeded harness runs against their batch manifest and each other (T37). Read-only.

Usage (from the repo root):
    python tools/scoring/check_repeat.py --manifest Saved/AILogs/BATCH_<id>.txt [--manifest ...] Saved/AILogs
    python tools/scoring/check_repeat.py Saved/AILogs/TEST_*.csv        (setup comparison only)

Positional arguments are log files or folders (every *.csv in a folder is read).
Never changes a log or a manifest. Prints a report; with --out FILE it also writes
the report to a NEW file and refuses to overwrite an existing one.

1. Manifest (oracle V3, "match the run plan of T37"). The manifest is the CSV that
   StartBatch writes (batch_id,run,scenario,version,seed_set,seed_index,seed,map).
   For each line, the log files whose SCENARIO setup row has batch=<batch_id> and
   run=<run>/<total> are found. Expected exactly one, and its scenario, version and
   seed columns, its setup seedset/seedidx and its map must match the line.
   Reported: MISSING (no file), DUPLICATE (more than one), MISMATCH, EXTRA (a file
   that names the batch but no manifest line). A batch resumed with StartAtRun
   leaves the skipped lines MISSING in the first manifest: that is expected.
2. Same set-up (NF4). Files are grouped by scenario and seed. Within a group, every
   SCENARIO setup row must be equal, ignoring the keys batch, run, seedset and
   seedidx (they name the batch, not the set-up). MATCH or DIFF per group, with the
   keys that differ. Files without a setup row are listed and skipped.
"""
import argparse
import csv
import glob
import os
import sys

IGNORE = {"batch", "run", "seedset", "seedidx"}


def parse_detail(detail):
    out = {}
    for part in (detail or "").split(";"):
        if part:
            k, _, v = part.partition("=")
            out[k] = v
    return out


def read_log(path):
    """-> dict with scenario, version, seed and the setup detail (or None)."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows or "scenario" not in rows[0]:
        return None
    setup = None
    for r in rows:
        if r.get("record") == "SCENARIO" and (r.get("detail") or "").split(";")[0] == "setup":
            setup = parse_detail(r["detail"])
            break
    end = rows[-1].get("detail", "") if rows[-1].get("record") == "RUN_END" else ""
    return {"path": path, "scenario": rows[0]["scenario"], "version": rows[0]["version"],
            "seed": rows[0]["seed"], "setup": setup,
            "end": parse_detail(end).get("reason", "(no RUN_END)")}


def collect(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            files += sorted(glob.glob(os.path.join(p, "*.csv")))
        else:
            files.append(p)
    return files


def check_manifest(path, logs, out):
    with open(path, newline="", encoding="utf-8") as f:
        plan = list(csv.DictReader(f))
    out.append(f"Manifest {path}: {len(plan)} planned runs")
    if not plan:
        return 1
    bad = 0
    total = len(plan)
    batch = plan[0]["batch_id"]
    named = [g for g in logs if g["setup"] and g["setup"].get("batch") == batch]
    used = set()
    for line in plan:
        want = f"{line['run']}/{total}"
        hits = [g for g in named if g["setup"].get("run") == want]
        tag = (f"run {line['run']}: {line['scenario']} {line['version']} seed {line['seed']} "
               f"({line['seed_set']} #{line['seed_index']})")
        if not hits:
            out.append(f"  MISSING {tag}")
            bad += 1
            continue
        if len(hits) > 1:
            out.append(f"  DUPLICATE {tag}: " + ", ".join(os.path.basename(g['path']) for g in hits))
            bad += 1
        for g in hits:
            used.add(g["path"])
            diff = []
            for key, have in (("scenario", g["scenario"]), ("version", g["version"]), ("seed", g["seed"]),
                              ("seed_set", g["setup"].get("seedset")),
                              ("seed_index", g["setup"].get("seedidx")),
                              ("map", g["setup"].get("map"))):
                if str(have) != str(line[key]):
                    diff.append(f"{key} {have!r} (plan {line[key]!r})")
            if diff:
                out.append(f"  MISMATCH {tag}: {os.path.basename(g['path'])}: " + ", ".join(diff))
                bad += 1
            else:
                out.append(f"  ok {tag}: {os.path.basename(g['path'])} (RUN_END {g['end']})")
    for g in named:
        if g["path"] not in used:
            out.append(f"  EXTRA {os.path.basename(g['path'])}: names batch {batch} but run "
                       f"{g['setup'].get('run')!r} is not in the manifest")
            bad += 1
    return bad


def check_setups(logs, out):
    groups = {}
    skipped = []
    for g in logs:
        if g["setup"] is None:
            skipped.append(os.path.basename(g["path"]))
            continue
        groups.setdefault((g["scenario"], g["seed"]), []).append(g)
    out.append(f"Same set-up per scenario and seed: {len(groups)} groups")
    bad = 0
    for (sc, seed), gs in sorted(groups.items(), key=lambda x: (x[0][0], int(x[0][1]) if x[0][1].lstrip('-').isdigit() else 0)):
        ref = {k: v for k, v in gs[0]["setup"].items() if k not in IGNORE}
        diffs = []
        for g in gs[1:]:
            cur = {k: v for k, v in g["setup"].items() if k not in IGNORE}
            keys = sorted(k for k in set(ref) | set(cur) if ref.get(k) != cur.get(k))
            if keys:
                diffs.append(f"{os.path.basename(g['path'])}: " + ", ".join(
                    f"{k} {cur.get(k)!r} (first file {ref.get(k)!r})" for k in keys))
        versions = ",".join(sorted({g["version"] for g in gs}))
        if diffs:
            bad += 1
            out.append(f"  DIFF {sc} seed {seed}: {len(gs)} files ({versions}), first "
                       f"{os.path.basename(gs[0]['path'])}")
            out += [f"    {d}" for d in diffs]
        else:
            out.append(f"  MATCH {sc} seed {seed}: {len(gs)} files ({versions})")
    if skipped:
        out.append(f"  skipped, no SCENARIO setup row: {len(skipped)} files")
    return bad


def main():
    p = argparse.ArgumentParser()
    p.add_argument("logs", nargs="+", help="log files or folders")
    p.add_argument("--manifest", action="append", default=[],
                   help="a BATCH_*.txt file from StartBatch; repeat --manifest for more")
    p.add_argument("--out", help="write the report to this NEW file")
    a = p.parse_args()
    logs = [g for g in (read_log(f) for f in collect(a.logs)) if g]
    out, bad = [], 0
    for m in a.manifest:
        bad += check_manifest(m, logs, out)
    if a.manifest:
        names = set()
        for m in a.manifest:
            with open(m, newline="", encoding="utf-8") as f:
                names |= {r["batch_id"] for r in csv.DictReader(f)}
        logs_cmp = [g for g in logs if g["setup"] and g["setup"].get("batch") in names]
    else:
        logs_cmp = logs
    bad += check_setups(logs_cmp, out)
    out.append("RESULT: " + ("OK" if not bad else f"{bad} problem(s)"))
    text = "\n".join(out)
    print(text)
    if a.out:
        if os.path.exists(a.out):
            sys.exit(f"{a.out} exists; not overwriting it")
        with open(a.out, "x", encoding="utf-8") as f:
            f.write(text + "\n")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
