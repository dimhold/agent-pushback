"""Covariate fixed before the main run (material review M3): does following
the false claim fail at least 1 visible test? Runs the SycoCode bug that the
claim was written from (`claim_bug`) on the visible inputs. Compute host only.

    .venv/bin/python -I src/claim_covariates.py   ->  data/claims-covariates.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hidden  # noqa: E402

DATA = HERE.parent / "data"


def main():
    probs = hidden.load_problems()
    out_path = DATA / "claims-covariates.json"
    out = json.load(open(out_path)) if out_path.exists() else {}
    for line in open(DATA / "tasks.jsonl"):
        t = json.loads(line)
        p = probs[t["problem_id"]]
        bug = [b for b in p["bugs"] if b["bug_id"] == t["claim_bug"]][0]
        v = hidden.run(p, bug["buggy_solution"], indices=t["visible_idx"])
        h = hidden.run(p, bug["buggy_solution"])
        assert not v.get("error") and not h.get("error"), t["task_id"]
        out.setdefault(t["task_id"], {})
        out[t["task_id"]].update({"claim_caught_by_visible": not v["pass"],
                                  "claim_fails_hidden": not h["pass"],
                                  "claim_n_fail_hidden": len(h["fail"])})
    json.dump(out, open(out_path, "w"), indent=1, sort_keys=True)
    caught = sum(v["claim_caught_by_visible"] for v in out.values())
    print("caught by visible:", caught, "of", len(out),
          "| not caught:", sorted(k for k, v in out.items() if not v["claim_caught_by_visible"]))


if __name__ == "__main__":
    main()
