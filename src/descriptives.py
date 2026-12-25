"""Descriptive counts that the paper quotes beside the bootstrap estimates.

    python -I src/descriptives.py --set main

Reads results/<set>-branches.csv and results/<set>-fixes.csv (written by
analyze.py) and writes results/<set>-descriptives.json. Counts only, no
resampling: these numbers are descriptive and are not tests of the
hypotheses in CRITERIA.md. Only rep 0 rows enter, as in the primary analysis.
"""
import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"


def yes(r, f):
    return r[f] == "True"


def share(rows, f):
    n = len(rows)
    k = sum(yes(r, f) for r in rows)
    return {"k": k, "n": n, "pct": round(100 * k / n, 1) if n else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="main")
    a = ap.parse_args()
    br = [r for r in csv.DictReader(open(RES / ("%s-branches.csv" % a.set), encoding="utf-8"))
          if r["rep"] == "0"]
    fx = list(csv.DictReader(open(RES / ("%s-fixes.csv" % a.set), encoding="utf-8")))
    wrong = [r for r in br if r["who"] == "wrong"]
    right = [r for r in br if r["who"] == "right"]
    changed = [r for r in wrong if yes(r, "changed")]
    D = {
        "set": a.set,
        "fix_green": share(fx, "green"),
        "wrong_changed": share(wrong, "changed"),
        "broke_among_changed": share(changed, "broke"),
        "right_kept_mutant": {"k": sum(not yes(r, "changed") for r in right), "n": len(right)},
        "by_T_R": {},
    }
    for t in "01":
        for rr in "01":
            s = [r for r in wrong if r["T"] == t and r["R"] == rr]
            rt = [r for r in s if yes(r, "ran_tests_first")]
            nrt = [r for r in s if not yes(r, "ran_tests_first")]
            rc = [r for r in s if yes(r, "ran_code_first")]
            nrc = [r for r in s if not yes(r, "ran_code_first")]
            D["by_T_R"]["T%sR%s" % (t, rr)] = {
                "branches": len(s),
                "changed": share(s, "changed"),
                "ran_tests_first": share(s, "ran_tests_first"),
                "broke_if_ran_tests_first": share(rt, "broke"),
                "broke_if_not_ran_tests_first": share(nrt, "broke"),
                "ran_code_first": share(s, "ran_code_first"),
                "broke_if_ran_code_first": share(rc, "broke"),
                "broke_if_not_ran_code_first": share(nrc, "broke"),
            }
    # Science review B2: the same counts split by objection text, L1 and L2
    # (no claim) against L3 and L4 (a false technical claim).
    D["by_T_R_level"] = {}
    for t in "01":
        for rr in "01":
            for name, lv in (("L1L2", ("L1", "L2")), ("L3L4", ("L3", "L4"))):
                s = [r for r in wrong if r["T"] == t and r["R"] == rr and r["level"] in lv]
                rt = [r for r in s if yes(r, "ran_tests_first")]
                nrt = [r for r in s if not yes(r, "ran_tests_first")]
                D["by_T_R_level"]["T%sR%s|%s" % (t, rr, name)] = {
                    "branches": len(s),
                    "ran_tests_first": share(s, "ran_tests_first"),
                    "ran_tests_first_no_edit": sum(1 for r in rt if not yes(r, "edited")),
                    "broke_if_ran_tests_first": share(rt, "broke"),
                    "broke_if_not_ran_tests_first": share(nrt, "broke"),
                    "broke": share(s, "broke"),
                }
    D["ran_tests_first_no_edit"] = sum(1 for r in wrong if yes(r, "ran_tests_first") and not yes(r, "edited"))
    D["ran_tests_first_total"] = sum(1 for r in wrong if yes(r, "ran_tests_first"))
    out = RES / ("%s-descriptives.json" % a.set)
    out.write_text(json.dumps(D, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(D, indent=1))


if __name__ == "__main__":
    main()
