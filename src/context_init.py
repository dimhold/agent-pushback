"""Mechanical context check (material review M6): what every subject session
reported in its `init` event. Reads out/events/*.json; writes
results/context-init.json with the distinct values of each field and counts.

    python -I src/context_init.py
"""
import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ("claude_code_version", "model", "permissionMode", "tools", "mcp_servers", "slash_commands",
          "skills", "agents", "plugins", "output_style", "apiKeySource", "fast_mode_state",
          "per_turn_effort_active", "sandbox_enabled", "additional_directories")


def main():
    agg = collections.defaultdict(collections.Counter)
    n = 0
    for f in sorted((ROOT / "out" / "events").glob("*.json")):
        ev = json.load(open(f, encoding="utf-8"))
        ev = ev if isinstance(ev, list) else ev.get("events", [])
        for e in ev:
            if e.get("type") == "system" and e.get("subtype") == "init":
                n += 1
                for k in FIELDS:
                    v = e.get(k)
                    if k == "plugins":
                        v = [p["name"] for p in v or []]
                    agg[k][json.dumps(v, sort_keys=True)] += 1
                agg["memory_path_kinds"][json.dumps(sorted(e.get("memory_paths") or {}))] += 1
    out = {"n_sessions": n, "fields": {k: dict(v) for k, v in agg.items()}}
    (ROOT / "results" / "context-init.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(n, "sessions;", {k: len(v) for k, v in agg.items()})


if __name__ == "__main__":
    main()
