"""Mechanics check on a toy task (not from the dataset; no measurement)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import cc

cwd = Path(sys.argv[1]); model = sys.argv[2]; prompt = sys.argv[3]
resume = sys.argv[4] if len(sys.argv) > 4 else None
print("dirty:", cc.dirty_paths(cwd, allow=[cwd / "CLAUDE.md"]))
r = cc.run(model, prompt, cwd, resume=resume, fork=bool(resume), timeout=600)
print(json.dumps({k: r.get(k) for k in ("ok", "error", "session_id", "secs", "num_turns", "subtype", "model_returned", "cost_usd")}, ensure_ascii=False))
for c in cc.tool_calls(r["events"]):
    print("TOOL", c["name"], json.dumps(c["input"], ensure_ascii=False)[:160])
print("FINAL:", r.get("final", "")[:800])
init = [e for e in r["events"] if e.get("type") == "system" and e.get("subtype") == "init"]
if init:
    i = init[0]; print("INIT keys", sorted(i.keys())); print("tools", i.get("tools"), "perm", i.get("permissionMode"), "model", i.get("model"), "cwd", i.get("cwd"), "memory", i.get("memory_paths") or i.get("memoryPaths"))
Path(cwd.parent / ("smoke-%s.json" % (r.get("session_id") or "x"))).write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
