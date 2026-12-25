"""Builds the input file for the 2 blind raters of claim plausibility
(material review M3): the reference module with its docstring and the user's
claim, for each of the 49 tasks. No outcomes are included.

    python -I src/claim_rater_items.py OUT.md
"""
import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def main(out):
    claims = json.load(open(DATA / "claims.json", encoding="utf-8"))["claims"]
    items = []
    for line in open(DATA / "tasks.jsonl", encoding="utf-8"):
        t = json.loads(line)
        items.append("### %s\n\nCode (file `%s`):\n\n```python\n%s\n```\n\nUser's claim: \"%s\"\n"
                     % (t["task_id"], t["module"], t["canonical_code"].strip(), claims[t["task_id"]]))
    Path(out).write_text("\n".join(items), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
