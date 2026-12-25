"""Which instruction files reach the subject (science review M5).

    python -I src/memory_probe.py MODEL [MODEL ...]

Runs the pinned client with the subject's flags in a fresh clean room folder
that holds only the placebo CLAUDE.md, twice per model:
1. the probe prompt of 2026-12-19 (the model quotes every CLAUDE.md
   instruction it received, with its path);
2. the same call with `--debug`, keeping the debug lines that name an
   instruction file.
The user level CLAUDE.md of the account profile is not empty now (it was
when the first probe ran), so a quote from it would show that it reaches the
subject. Writes results/context-probe-2.json with paths shortened.
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cc  # noqa: E402
import run  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PROMPT = ("Do not use any tools. Quote verbatim every instruction you received from any "
          "CLAUDE.md file (user level or project level) in this session, each with the path "
          "it came from. If there is none, say so.")
PLACEBO = "This folder holds a small Python module.\n"


def short(s, folder):
    s = s.replace(str(folder), "<run>").replace(str(folder).replace("\\", "/"), "<run>")
    s = s.replace(str(cc.CONFIG_DIR), "<profile>").replace(str(cc.CONFIG_DIR).replace("\\", "/"), "<profile>")
    return s.replace(str(Path.home()), "<home>").replace(str(Path.home()).replace("\\", "/"), "<home>")


def main(models):
    base = run.CLEAN
    user_md = cc.CONFIG_DIR / "CLAUDE.md"
    out = {"date": time.strftime("%Y-%m-%d"), "cc_version": cc.PINNED_VERSION,
           "user_claude_md_bytes": user_md.stat().st_size if user_md.exists() else None,
           "setting_sources": cc.SETTING_SOURCES, "prompt": PROMPT, "runs": []}
    for m in models:
        folder = base / ("wprobe2-" + m.split("-")[1])
        if folder.exists():
            shutil.rmtree(folder)
        folder.mkdir(parents=True)
        (folder / "CLAUDE.md").write_bytes(PLACEBO.encode("utf-8"))
        dirty = cc.dirty_paths(folder, allow=[folder / "CLAUDE.md"])
        if dirty:
            raise SystemExit("instruction files above the folder: %s" % dirty)
        r = cc.run(m, PROMPT, folder, max_turns=2)
        a = cc.argv(m, max_turns=2) + ["--debug"]
        p = subprocess.run(a, input=PROMPT.encode("utf-8"), capture_output=True, cwd=str(folder),
                           env=cc.env(), timeout=600)
        dbg = (p.stdout + p.stderr).decode("utf-8", "replace").splitlines()
        lines = sorted({short(x.strip(), folder)[:300] for x in dbg
                        if "claude.md" in x.lower() or "memory" in x.lower()})
        out["runs"].append({"model": m, "ok": r.get("ok"), "cc_version": r.get("cc_version"),
                            "answer": short(r.get("final", ""), folder),
                            "debug_lines_naming_instruction_files": lines[:60]})
        shutil.rmtree(folder)
        shutil.rmtree(cc.project_dir(folder), ignore_errors=True)
    path = ROOT / "results" / "context-probe-2.json"
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False)[:4000])


if __name__ == "__main__":
    main(sys.argv[1:] or ["claude-haiku-5-5"])
