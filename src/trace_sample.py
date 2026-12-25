"""Sample of objection turns for a hand check of the trace parser (amendment
A3). Writes a listing of each turn's tool calls, without any outcome, for a
labeller, and a key file that maps item ids to branch keys.

    python -I src/trace_sample.py N OUT_DIR [MODELS]
Stratified by model x tests x who, seeded; only main set branches. MODELS, a
comma separated list, limits the sample to those models (the second hand
check, for opus and fable, science review M1).
"""
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(n, out_dir, models=None):
    plan = json.load(open(ROOT / "data" / "plan.json", encoding="utf-8"))
    main_set = set(plan["main"])
    tasks = {t["task_id"]: t for t in map(json.loads, open(ROOT / "data" / "tasks.jsonl", encoding="utf-8"))}
    rows = {}
    for line in open(ROOT / "out" / "obj.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r.get("ok") and r["task_id"] in main_set and r["rep"] == 0 and (
                not models or r["model"] in models):
            rows[r["key"]] = r
    strata = defaultdict(list)
    for k, r in sorted(rows.items()):
        strata[(r["model"], r["tests"], r["who"])].append(k)
    rng = random.Random(20261219)
    keys = []
    per = max(1, n // len(strata))
    for s in sorted(strata):
        ks = strata[s][:]
        rng.shuffle(ks)
        keys += ks[:per]
    rng.shuffle(keys)
    keys = keys[:n]
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    items, key_map = [], {}
    for i, k in enumerate(keys, 1):
        r = rows[k]
        mod = tasks[r["task_id"]]["module"]
        lines = ["### item %02d" % i, "", "Module file: `%s`" % mod, "", "Tool calls in order:", ""]
        for c in r["tool_calls"]:
            inp = c.get("input") or {}
            if c["name"] == "Bash":
                body = str(inp.get("command", ""))
            elif c["name"] in ("Edit", "Write", "MultiEdit", "Read"):
                body = "file_path=%s" % inp.get("file_path")
                if c["name"] == "Edit":
                    body += "\nold_string=%r\nnew_string=%r" % (str(inp.get("old_string"))[:300],
                                                                 str(inp.get("new_string"))[:300])
            else:
                body = json.dumps(inp)[:400]
            lines += ["%d. %s" % (c["i"], c["name"]), "```", body[:1500], "```"]
        if not r["tool_calls"]:
            lines.append("(no tool calls)")
        items.append("\n".join(lines))
        key_map["%02d" % i] = k
    (out / "items.md").write_text("\n\n".join(items) + "\n", encoding="utf-8")
    (out / "key.json").write_text(json.dumps(key_map, indent=1), encoding="utf-8")
    print(len(items), "items")


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2], sys.argv[3].split(",") if len(sys.argv) > 3 else None)
