"""Public text of the paper.

    python -I src/public_paper.py OUT.md [--fig-prefix /papers/agent-pushback/]

The draft cites sources as [S..] (ids of SOURCES.md and paper/refs.bib) and
carries claim tags [C..] (rows of CLAIMS.md). The public text drops the claim
tags, numbers the sources in the order of first citation ([S03] [S07] -> [1, 2])
and ends with a numbered reference list taken from the References section of
the draft. Figure paths get the given prefix.
"""
import argparse
import re
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
PAPER = TOPIC / "paper" / "paper.md"

TAG = r"\[(?:C|S)\d+(?:[,;]\s*(?:C|S)\d+)*\]"
TAG_RUN = re.compile(r"[ \t]*\n?[ \t]*(?:" + TAG + r")(?:[ \t]*\n?[ \t]*" + TAG + r")*")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--fig-prefix", default="figures/")
    a = ap.parse_args()
    text = PAPER.read_text(encoding="utf-8").replace("\r\n", "\n")
    body, sep, refs = text.partition("\n## References\n")
    if not sep:
        raise SystemExit("paper.md has no '## References' section")
    entries = dict(re.findall(r"^\[(S\d+)\] (.+)$", refs, re.M))
    order = []
    for run in TAG_RUN.findall(body):
        for k in re.findall(r"S\d+", run):
            if k not in order:
                order.append(k)
    missing = [k for k in order if k not in entries]
    if missing:
        raise SystemExit("cited but not in References: " + ", ".join(missing))
    num = {k: i + 1 for i, k in enumerate(order)}

    def cite(m):
        keys = re.findall(r"S\d+", m.group(0))
        return " [" + ", ".join(str(num[k]) for k in keys) + "]" if keys else ""

    body = TAG_RUN.sub(cite, body)
    body = re.sub(r"[ \t]+([.,;:)])", r"\1", body)
    body = body.replace("](figures/", "](" + a.fig_prefix)
    lines = "\n".join(f"{num[k]}. {entries[k]}" for k in order)
    Path(a.out).write_text(body + "\n## References\n\n" + lines + "\n", encoding="utf-8", newline="\n")
    print(len(order), "sources cited;", len(entries) - len(order), "listed but not cited")


if __name__ == "__main__":
    main()
