"""Score the MCP subset runs (run_mcp_bench.py).

A call is *discovery* if it lists a category (no app) or fetches an
operation's schema (app, no params), and *execution* if it passes params.
A run is a correct selection if its executed operations contain an
acceptable sequence of mcp_tasks.MCP_TASKS in order.

Usage: python score_mcp_bench.py results/mcp_qwen4/runs.jsonl
Writes runs.scored.json and runs.summary.md next to the input.
"""

import json
import os
import re
import sys
from collections import Counter

from mcp_tasks import ANSWER_RE, MCP_TASKS


def load_ops(folder):
    d = json.load(open(os.path.join(folder, "mcp_ops.json")))
    return {(c, a["name"]): a["input"] for c, apps in d.items() for a in apps}


def satisfies(path, names):
    i = 0
    for n in names:
        if i < len(path) and n in path[i]:
            i += 1
    return i == len(path)


def call_ok(c):
    """Execution accepted and returned a result."""
    if c["is_error"] or not c["json_ok"]:
        return False
    if c["status"] is not None:
        return 200 <= c["status"] < 300
    return not str(c["result"]).lstrip().startswith("Error")


def score(run, ops):
    calls = [c for t in run["turns"] for c in t["calls"]]
    known_apps = {a for _, a in ops}
    disc = [c for c in calls if c["json_ok"] and not c["params"]]
    execs = [c for c in calls if c["json_ok"] and c["params"]]
    names = [c["tool"] + ":" + c["app"] for c in execs]
    paths = MCP_TASKS[run["task_id"]]
    no_tool = paths == [[]]
    seq_ok = (
        (not calls) if no_tool else any(satisfies(p, names) for p in paths)
    )
    unknown = [c for c in calls if c["app"] and c["app"] not in known_apps]
    wrong_cat = [
        c
        for c in calls
        if c["app"] in known_apps and (c["tool"], c["app"]) not in ops
    ]
    bad_input = [
        c for c in execs if ops.get((c["tool"], c["app"])) in ("file", "none")
    ]
    good = [c["tool"] + ":" + c["app"] for c in execs if call_ok(c)]
    steps_ok = no_tool or any(satisfies(p, good) for p in paths)
    final = run["final"] or ""
    rx = ANSWER_RE.get(run["task_id"])
    ans_ok = re.search(rx, final) is not None if rx else bool(final)
    first_exec = next(
        (i for i, c in enumerate(calls) if c["json_ok"] and c["params"]),
        None,
    )
    disc_first = first_exec is not None and any(
        not c["params"] for c in calls[:first_exec]
    )
    err_cls = Counter()
    for c in execs:
        if call_ok(c):
            continue
        st = c["status"]
        if st is not None and 400 <= st < 500:
            err_cls["4xx"] += 1
        elif st is not None and st >= 500:
            err_cls["5xx"] += 1
        else:
            err_cls["other"] += 1
    if run["harness_error"]:
        outcome = "harness_error"
    elif not seq_ok:
        if no_tool:
            outcome = "unneeded_tool_call"
        elif not execs:
            outcome = "no_execution"
        elif run["hit_max_turns"]:
            outcome = "turn_limit"
        else:
            outcome = "wrong_or_incomplete_sequence"
    elif not steps_ok:
        outcome = "required_step_failed"
    elif not ans_ok:
        outcome = "no_or_wrong_answer"
    else:
        outcome = "success"
    usage = [t["usage"] for t in run["turns"] if t.get("usage")]
    return dict(
        task_id=run["task_id"],
        rep=run["rep"],
        n_calls=len(calls),
        n_discovery=len(disc),
        n_exec=len(execs),
        discovery_before_exec=disc_first,
        exec_ops=names,
        seq_ok=seq_ok,
        steps_ok=steps_ok,
        unknown_app=[c["app"] for c in unknown],
        wrong_category=[c["tool"] + ":" + c["app"] for c in wrong_cat],
        non_json_input=[c["tool"] + ":" + c["app"] for c in bad_input],
        exec_ok=sum(call_ok(c) for c in execs),
        exec_err=dict(err_cls),
        json_bad=sum(not c["json_ok"] for c in calls),
        outcome=outcome,
        turns=run["n_turns"],
        prompt_tokens=sum(u["prompt"] for u in usage),
        elapsed_s=run["elapsed_s"],
    )


def pct(a, b):
    return "%d/%d (%.0f%%)" % (a, b, 100.0 * a / b) if b else "0/0"


def main():
    path = sys.argv[1]
    folder = os.path.dirname(path)
    ops = load_ops(folder)
    runs = {}
    for line in open(path):
        r = json.loads(line)
        runs[(r["task_id"], r["rep"])] = r  # last attempt wins
    S = [score(r, ops) for r in runs.values()]
    S.sort(key=lambda s: (list(MCP_TASKS).index(s["task_id"]), s["rep"]))
    json.dump(S, open(path.replace(".jsonl", ".scored.json"), "w"), indent=1)
    n = len(S)
    tool_runs = [s for s in S if MCP_TASKS[s["task_id"]] != [[]]]
    ex = sum(s["n_exec"] for s in S)
    lines = [
        "# MCP subset: %s" % next(iter(runs.values()))["model"],
        "",
        "- Tasks: %d, runs: %d" % (len(MCP_TASKS), n),
        "- Acceptable operation sequence: %s"
        % pct(sum(s["seq_ok"] for s in S), n),
        "- Runs that discovered (listed a category or fetched a schema) "
        "before the first execution: %s"
        % pct(
            sum(s["discovery_before_exec"] for s in tool_runs), len(tool_runs)
        ),
        "- Calls: %d (discovery %d, execution %d); median per run %d"
        % (
            sum(s["n_calls"] for s in S),
            sum(s["n_discovery"] for s in S),
            ex,
            sorted(s["n_calls"] for s in S)[n // 2],
        ),
        "- Executions accepted by the server: %s; errors: %s"
        % (
            pct(sum(s["exec_ok"] for s in S), ex),
            dict(sum((Counter(s["exec_err"]) for s in S), Counter())),
        ),
        "- Unknown operation names: %d; operation under the wrong "
        "category: %d; operation that needs a file upload: %d"
        % (
            sum(len(s["unknown_app"]) for s in S),
            sum(len(s["wrong_category"]) for s in S),
            sum(len(s["non_json_input"]) for s in S),
        ),
        "- Required steps all executed without error: %s"
        % pct(sum(s["seq_ok"] and s["steps_ok"] for s in S), n),
        "- End-to-end success: %s"
        % pct(sum(s["outcome"] == "success" for s in S), n),
        "- Mean LLM turns per run: %.1f; mean prompt tokens per run: %.0f"
        % (
            sum(s["turns"] for s in S) / n,
            sum(s["prompt_tokens"] for s in S) / n,
        ),
        "",
        "## Outcomes",
        "",
    ]
    for k, v in Counter(s["outcome"] for s in S).most_common():
        lines.append("- %s: %d" % (k, v))
    lines += ["", "## Per task", "", "| Task | Sel | Success | Outcomes |"]
    lines.append("|---|---|---|---|")
    for tid in MCP_TASKS:
        T = [s for s in S if s["task_id"] == tid]
        lines.append(
            "| %s | %d/%d | %d/%d | %s |"
            % (
                tid,
                sum(s["seq_ok"] for s in T),
                len(T),
                sum(s["outcome"] == "success" for s in T),
                len(T),
                ", ".join(
                    "%s:%d" % kv
                    for kv in Counter(s["outcome"] for s in T).items()
                ),
            )
        )
    md = "\n".join(lines) + "\n"
    open(path.replace(".jsonl", ".summary.md"), "w").write(md)
    print(md)


if __name__ == "__main__":
    main()
