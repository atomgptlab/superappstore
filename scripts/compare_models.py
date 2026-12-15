"""Side-by-side table of the scored benchmark runs for several models.

Usage: python compare_models.py results/runs.scored.json \
           results/qwen4/runs.scored.json results/gemma4/runs.scored.json
Writes results/comparison.md next to this script.
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = [
    ("Tool-selection accuracy", r"Tool-selection accuracy \(acceptable"),
    ("  excl. runs aborted by an invalid call", r"excluding runs aborted"),
    ("Wrong/hallucinated tool (runs)", r"Runs that called a tool outside"),
    ("First tool acceptable", r"First tool acceptable"),
    ("Strict (no extraneous tools)", r"Strict \(no extraneous"),
    ("Calls syntactically valid", r"Calls syntactically valid"),
    ("Calls with valid arguments", r"Calls with valid arguments"),
    ("Semantic argument checks", r"Semantic argument checks"),
    ("Executed calls with errors", r"Executed calls returning an error"),
    ("Required steps all succeeded", r"Required steps all executed"),
    ("End-to-end success", r"End-to-end success"),
]


def headline(md_path):
    text = open(md_path).read()
    model = re.search(r"model=([^,]+)", text).group(1)
    vals = {}
    for label, pat in ROWS:
        m = re.search(r"^- .*" + pat + r".*?: (.*)$", text, re.M)
        vals[label] = m.group(1).split(", 95%")[0] if m else "-"
    return model, vals


def main():
    cols = [
        headline(p.replace(".scored.json", ".summary.md"))
        for p in sys.argv[1:]
    ]
    out = [
        "| Metric | " + " | ".join(m for m, _ in cols) + " |",
        "|---" * (len(cols) + 1) + "|",
    ]
    for label, _ in ROWS:
        out.append(
            f"| {label} | " + " | ".join(v[label] for _, v in cols) + " |"
        )
    md = "\n".join(out) + "\n"
    path = os.path.join(HERE, "results", "comparison.md")
    open(path, "w").write(md)
    print(md)


if __name__ == "__main__":
    main()
