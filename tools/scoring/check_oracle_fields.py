"""check_oracle_fields.py (T40)

Checks that every log field the scoring oracle reads exists.

Reads the field list (the ```fields block, section 10) of docs/eval/scoring_oracle.md,
the log format docs/eval/ai_log_format.md, and one or more AI log CSV files. For each
field it reports:

  seen        the record (and key, if any) appears in at least one of the given logs
  documented  not in these logs, but described in ai_log_format.md
  planned     not there yet; the oracle names the planned item (E1 to E8) and task
  MISSING     none of the above: the oracle reads a field that does not exist

It prints no behaviour counts and no results. Logs are only read, never changed.
With --report the output goes to a NEW file (an existing file is never overwritten).
Exit code 1 if any field is MISSING, else 0.

Usage (from the repo root):
  python tools/scoring/check_oracle_fields.py --report results/T40_field_check.txt LOG.csv [LOG.csv ...]
"""
import argparse
import csv
import os
import re
import sys

ORACLE = os.path.join("docs", "eval", "scoring_oracle.md")
FORMAT = os.path.join("docs", "eval", "ai_log_format.md")


def read_fields(path):
    text = open(path, encoding="utf-8").read()
    m = re.search(r"```fields\n(.*?)```", text, re.S)
    if not m:
        sys.exit(f"no ```fields block in {path}")
    fields = []
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        parts = [p.strip() for p in line.split("|")]
        while len(parts) < 4:
            parts.append("")
        fields.append(tuple(parts[:4]))  # record, key, used_in, planned
    return fields


def tokens(detail):
    return [t.strip() for t in (detail or "").split(";") if t.strip()]


def key_in_detail(key, detail):
    for t in tokens(detail):
        if t == key:
            return True
        if "=" in t:
            k, v = t.split("=", 1)
            if k == key or v == key:
                return True
    return False


def seen_in(rows, record, key):
    for r in rows:
        if r.get("record") != record:
            continue
        if key == "-":
            return True
        if key_in_detail(key, r.get("detail", "")):
            return True
    return False


def documented(fmt_text, record, key):
    if f"`{record}`" not in fmt_text and record not in fmt_text:
        return False
    if key == "-":
        return True
    return (f"`{key}`" in fmt_text or f"{key}=" in fmt_text
            or f"`{key};" in fmt_text or f"{key}\\|" in fmt_text)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("logs", nargs="+")
    p.add_argument("--oracle", default=ORACLE)
    p.add_argument("--format", default=FORMAT)
    p.add_argument("--report", help="write the report to this NEW file")
    a = p.parse_args()

    fields = read_fields(a.oracle)
    fmt_text = open(a.format, encoding="utf-8").read()
    logs = {}
    for path in a.logs:
        with open(path, newline="", encoding="utf-8-sig") as f:
            logs[os.path.basename(path)] = list(csv.DictReader(f))

    out = [f"Oracle field check (T40): {len(fields)} fields, {len(logs)} log file(s)",
           "Files: " + ", ".join(logs), ""]
    missing = 0
    for record, key, used, planned in fields:
        hits = [name for name, rows in logs.items() if seen_in(rows, record, key)]
        if hits:
            status = f"seen ({len(hits)}/{len(logs)} files)"
        elif planned:
            status = f"planned: {planned}"
        elif documented(fmt_text, record, key):
            status = "documented, not in these logs"
        else:
            status = "MISSING"
            missing += 1
        label = record if key == "-" else f"{record} {key}"
        out.append(f"{label:<34} {status:<34} used in {used}")
    out += ["", f"MISSING: {missing}" + ("" if missing else " (OK)")]
    text = "\n".join(out) + "\n"

    if a.report:
        if os.path.exists(a.report):
            sys.exit(f"{a.report} exists; choose a new file name (nothing written)")
        os.makedirs(os.path.dirname(a.report) or ".", exist_ok=True)
        with open(a.report, "x", encoding="utf-8") as f:
            f.write(text)
        print(f"report written to {a.report}")
    print(text, end="")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
