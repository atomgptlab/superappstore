"""Score AGAPI tool-selection runs against the expert-specified task set.

Per run:
  first_ok     first tool called is acceptable (first slot of any path, or
               an aux lookup); for no-tool tasks, no call was made
  seq_ok       some acceptable path is satisfied (tool-selection accuracy)
  strict_ok    seq_ok and no call outside the acceptable set
  syntax       per call: JSON parses, tool name well formed, schema-valid
  semantic_ok  all arg_checks of the task pass
  exec_errors  calls that returned an error or raised, classified as
               arg (tool rejected the arguments), tool (tool failed on
               accepted input), rate (platform rate limit) or no_data
               (correct "not found" answer from the tool)
  arg_valid    per call: syntactically valid and not rejected by the tool
  outcome      one primary label (success or failure category)

Usage: python score_toolsel_bench.py results/runs.jsonl
Writes <runs>.scored.json, <runs>.summary.md and <runs>.table.tex
"""

import collections
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
try:
    from agapi.agents.schema import TOOLS_SCHEMA

    KNOWN = {t["function"]["name"] for t in TOOLS_SCHEMA}
except Exception:  # scoring without agapi installed
    KNOWN = set()

CLARIFY = re.compile(
    r"(?i)(would you like|could you (let me know|clarify|provide)|"
    r"let me know|what would you like|how can i help|please (provide|"
    r"specify|clarify)|ready to help|do you want)"
)


ERR_CLASSES = [
    ("rate", r"Please wait|\b429\b|rate limit"),
    ("no_data", r"not found|No materials with"),
    (
        "arg",
        r"could not convert|invalid literal|unexpected keyword|"
        r"missing \d+ required|Unknown function|Invalid JSON|"
        r"Expecting value",
    ),
]
HTTP4XX = re.compile(r"\b4(00|22)\b|Unprocessable")


def err_class(msg, args_flawed=False):
    """Cause of a tool error. A bare 400/422 counts as an argument error
    only if the arguments were independently found to be flawed; several
    endpoints return 422 for valid input (checked by direct calls)."""
    for name, pat in ERR_CLASSES:
        if re.search(pat, str(msg), re.I):
            return name
    if args_flawed and HTTP4XX.search(str(msg)):
        return "arg"
    return "tool"


def poscar_ok(text):
    """Header of a VASP POSCAR: title, scale, three lattice vectors."""
    lines = str(text).split("\n")
    if len(lines) < 5:
        return None if "...[+" in str(text) else False
    try:
        if len(lines[1].split()) != 1:  # scale line (title missing?)
            return False
        float(lines[1])
        for ln in lines[2:5]:
            v = [float(x) for x in ln.split()]
            if len(v) != 3:
                return False
        return True
    except Exception:
        return False


def pair_calls(run):
    """Attach each executed call to the call the model emitted."""
    calls = calls_of(run)
    execs = list(run["executions"])
    out = []
    for c in calls:
        e = execs.pop(0) if (c["json_ok"] and execs) else None
        out.append((c, e))
    return out


def calls_of(run):
    return [c for t in run["turns"] for c in t["calls"]]


def satisfies(path, names):
    i = 0
    for n in names:
        if i < len(path) and n in path[i]:
            i += 1
    return i == len(path)


def norm(s):
    return re.sub(r"\s+", "", str(s)).lower()


def check_one(chk, args):
    op, v = chk["op"], chk["value"]
    if chk["arg"] == "*":
        val = " ".join(str(x) for x in args.values())
    else:
        if chk["arg"] not in args:
            return op == "approx_if_present"
        val = args[chk["arg"]]
    try:
        if op == "eq_ci":
            return norm(val) == norm(v)
        if op == "contains_any_ci":
            return any(norm(x) in norm(val) for x in v)
        if op == "contains_all_ci":
            return all(norm(x) in norm(val) for x in v)
        if op in ("approx", "approx_if_present"):
            return math.isclose(float(val), float(v), rel_tol=0.02)
        if op == "list_eq":
            if isinstance(val, str):
                val = json.loads(val)
            flat = [
                x for r in val for x in (r if isinstance(r, list) else [r])
            ]
            if len(flat) == 9:  # 3x3 diagonal matrix
                flat = [flat[0], flat[4], flat[8]]
            return [int(x) for x in flat] == list(v)
    except Exception:
        return False
    raise ValueError(op)


def semantic(task, calls):
    res = []
    for chk in task["arg_checks"]:
        rel = [
            c
            for c in calls
            if c["name"] in chk["tools"] and isinstance(c["args"], dict)
        ]
        if not rel:
            res.append(None)  # tool never called: counted under selection
            continue
        if chk["op"] == "covers_ci":
            seen = {norm(c["args"].get(chk["arg"], "")) for c in rel}
            res.append(all(norm(x) in seen for x in chk["value"]))
        else:
            res.append(any(check_one(chk, c["args"]) for c in rel))
    return res


def score_run(task, run):
    calls = calls_of(run)
    names = [c["name"] for c in calls]
    paths = task["paths"]
    no_tool = paths == [[]]
    allowed = set(task["aux"]) | {t for p in paths for s in p for t in s}
    firsts = {t for p in paths if p for t in p[0]} | set(task["aux"])

    if no_tool:
        first_ok = seq_ok = not names
    else:
        first_ok = bool(names) and names[0] in firsts
        seq_ok = any(satisfies(p, names) for p in paths)
    extraneous = [n for n in names if n not in allowed]
    strict_ok = seq_ok and not extraneous

    syn = dict(
        n=len(calls),
        bad_json=sum(not c["json_ok"] for c in calls),
        malformed_name=sum(c["name_malformed"] for c in calls),
        schema_invalid=sum(bool(c["schema_issues"]) for c in calls),
    )
    syn["valid"] = sum(
        c["json_ok"] and not c["name_malformed"] and not c["schema_issues"]
        for c in calls
    )
    sem = semantic(task, calls)
    sem_ok = all(x is not False for x in sem)
    execs = run["executions"]
    exec_err = [e for e in execs if e.get("error")]
    pairs = pair_calls(run)
    arg_valid = 0
    bad_poscar = 0
    for c, e in pairs:
        ok = (
            c["json_ok"] and not c["name_malformed"] and not c["schema_issues"]
        )
        flawed = not ok
        if isinstance(c["args"], dict):
            for k, v in c["args"].items():
                if "poscar" in k and poscar_ok(v) is False:
                    bad_poscar += 1
                    flawed = True
        if e is not None and e.get("error"):
            e["cls"] = err_class(e["error"], flawed)
            if e["cls"] == "arg":
                flawed = True
        arg_valid += not flawed
    # did every step of an acceptable path run without error at least once?
    good = [
        c["name"]
        for c, e in pairs
        if e is not None and (not e.get("error") or e.get("cls") == "no_data")
    ]
    steps_ok = no_tool or any(satisfies(p, good) for p in paths)
    final = run["final"] or ""
    crashed = final.startswith("Error:") or bool(run["harness_error"])
    ans_ok = (
        re.search(task["answer_re"], final) is not None
        if task.get("answer_re")
        else True
    )

    # primary outcome, most fundamental cause first
    if run["harness_error"]:
        outcome = "infrastructure"
    elif not seq_ok:
        if no_tool:
            outcome = "unneeded_tool_call"
        elif not names:
            asks = final.rstrip().endswith("?") or (
                len(final) < 600 and CLARIFY.search(final)
            )
            outcome = (
                "asked_clarification" if asks else "answered_without_tools"
            )
        elif (
            any(
                not c["json_ok"] or c["name_malformed"] or c["schema_issues"]
                for c in calls
            )
            and crashed
        ):
            outcome = "invalid_call_aborted_run"
        elif extraneous and not any(satisfies(p[:1], names) for p in paths):
            outcome = "wrong_tool"
        elif crashed:
            outcome = "execution_error_aborted_run"
        elif run["hit_max_iter"]:
            outcome = "iteration_limit"
        elif CLARIFY.search(final):
            outcome = "stopped_to_ask"
        elif extraneous:
            outcome = "wrong_tool"
        else:
            outcome = "incomplete_sequence"
    elif not sem_ok:
        outcome = "wrong_argument_value"
    elif not steps_ok:
        cls = {e["cls"] for e in exec_err} - {"no_data"}
        outcome = (
            "required_step_failed_bad_argument"
            if "arg" in cls
            else (
                "required_step_failed_rate_limit"
                if cls == {"rate"}
                else "required_step_failed_tool_error"
            )
        )
    elif crashed:
        outcome = "execution_error_aborted_run"
    elif not ans_ok:
        outcome = "wrong_final_answer"
    else:
        outcome = "success"
    # AGAPI trims long histories to the last N messages; the cut can drop
    # the assistant turn that issued pending tool calls, which strict APIs
    # (Anthropic) reject. That ends the run in the client, not the model.
    if (
        outcome == "execution_error_aborted_run"
        and "tool_call_id" in final
        and "not found" in final
    ):
        outcome = "client_context_error"

    return dict(
        task_id=task["id"],
        rep=run["rep"],
        category=task["category"],
        kind=task["kind"],
        tools=names,
        first_ok=first_ok,
        seq_ok=seq_ok,
        strict_ok=strict_ok,
        extraneous=extraneous,
        syntax=syn,
        semantic=sem,
        semantic_ok=sem_ok,
        exec_errors=[
            f"{e['name']}: {str(e['error'])[:120]}" for e in exec_err
        ],
        exec_err_cls=[e["cls"] for e in exec_err],
        arg_valid=arg_valid,
        bad_poscar=bad_poscar,
        steps_ok=steps_ok,
        n_exec=len(execs),
        answer_ok=ans_ok,
        outcome=outcome,
        elapsed_s=run["elapsed_s"],
    )


def pct(a, b):
    return f"{a}/{b} ({100 * a / b:.0f}%)" if b else "n/a"


def wilson(k, n, z=1.96):
    if not n:
        return (0, 0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (100 * (c - h), 100 * (c + h))


def main():
    runs_path = sys.argv[1]
    tasks = {
        t["id"]: t
        for t in json.load(
            open(
                sys.argv[2]
                if len(sys.argv) > 2
                else os.path.join(HERE, "tasks.json")
            )
        )
    }
    allruns = [json.loads(line) for line in open(runs_path)]
    # keep the last record per (task, rep); drop platform-outage runs,
    # which say nothing about the agent, and report how many there were
    last = {}
    for r in allruns:
        last[(r["task_id"], r["rep"])] = r
    # The outage rule is re-evaluated here rather than read from the
    # stored flag, so that records written under an older rule are
    # counted the way the current one counts them.
    try:
        from run_toolsel_bench import is_infra
    except Exception:  # agapi unavailable; fall back to the stored flag

        def is_infra(rec):
            return bool(rec.get("infra_error"))

    runs = [r for r in last.values() if not is_infra(r)]
    n_infra = len(last) - len(runs)
    S = [score_run(tasks[r["task_id"]], r) for r in runs]
    S.sort(key=lambda s: (s["task_id"], s["rep"]))
    base = runs_path.replace(".jsonl", "")
    json.dump(S, open(base + ".scored.json", "w"), indent=1)

    n = len(S)
    tool_runs = [s for s in S if s["syntax"]["n"]]
    ncalls = sum(s["syntax"]["n"] for s in S)
    nvalid = sum(s["syntax"]["valid"] for s in S)
    nexec = sum(s["n_exec"] for s in S)
    nexerr = sum(len(s["exec_errors"]) for s in S)
    sem_runs = [s for s in S if any(x is not None for x in s["semantic"])]
    sem_pass = sum(s["semantic_ok"] for s in sem_runs)
    k_seq = sum(s["seq_ok"] for s in S)
    lo, hi = wilson(k_seq, n)

    meta_p = base + ".meta.json"
    meta = json.load(open(meta_p)) if os.path.exists(meta_p) else {}
    L = [f"# AGAPI tool-selection benchmark: {os.path.basename(base)}", ""]
    if meta:
        L.append(
            "Setup: "
            + ", ".join(
                f"{k}={meta[k]}"
                for k in (
                    "model",
                    "temperature",
                    "dispatch",
                    "max_iterations",
                    "agapi_git",
                    "api_base",
                )
                if k in meta
            )
        )
        L.append("")
    done = [s for s in S if s["outcome"] != "invalid_call_aborted_run"]
    sel_ex = (sum(s["seq_ok"] for s in done), len(done))
    L += [
        f"- Tasks: {len(set(s['task_id'] for s in S))}, runs: {n}"
        f" (excluded {n_infra} runs lost to platform outages)",
        f"- Tool-selection accuracy (acceptable path satisfied): "
        f"{pct(k_seq, n)}, 95% CI {lo:.0f}-{hi:.0f}%",
        f"- Tool-selection accuracy excluding runs aborted by an invalid "
        f"call (selection not completed): "
        f"{pct(*sel_ex)}",
        f"- Runs that called a tool outside every acceptable path "
        f"(wrong or hallucinated tool): "
        f"{pct(sum(bool(s['extraneous']) and not s['seq_ok'] for s in S), n)};"
        f" hallucinated tool names: "
        f"{sum(1 for s in S for t in s['tools'] if t not in KNOWN)}",
        f"- First tool acceptable: {pct(sum(s['first_ok'] for s in S), n)}",
        f"- Strict (no extraneous tools): "
        f"{pct(sum(s['strict_ok'] for s in S), n)}",
        f"- Calls syntactically valid (JSON, name, schema): "
        f"{pct(nvalid, ncalls)}",
        f"  - bad JSON {sum(s['syntax']['bad_json'] for s in S)}, "
        f"malformed name {sum(s['syntax']['malformed_name'] for s in S)}, "
        f"schema-invalid {sum(s['syntax']['schema_invalid'] for s in S)}",
        f"- Calls with valid arguments (syntax + structure + accepted by "
        f"tool): {pct(sum(s['arg_valid'] for s in S), ncalls)}; malformed "
        f"POSCAR arguments: {sum(s['bad_poscar'] for s in S)}",
        f"- Semantic argument checks passed (runs with checkable calls): "
        f"{pct(sem_pass, len(sem_runs))}",
        f"- Executed calls returning an error: {pct(nexerr, nexec)}; by "
        f"cause: "
        + ", ".join(
            f"{k} {v}"
            for k, v in collections.Counter(
                c for s in S for c in s["exec_err_cls"]
            ).most_common()
        ),
        f"- Required steps all executed without error: "
        f"{pct(sum(s['steps_ok'] for s in S), n)}",
        f"- End-to-end success (all criteria): "
        f"{pct(sum(s['outcome'] == 'success' for s in S), n)}",
        f"- Runs with >=1 tool call: {len(tool_runs)}",
        "",
        "## Outcomes",
        "",
    ]
    oc = collections.Counter(s["outcome"] for s in S)
    for k, v in oc.most_common():
        L.append(f"- {k}: {v}")
    L += [
        "",
        "## By category",
        "",
        "| Category | Runs | Selection | First tool | Args (semantic) |"
        " Success |",
        "|---|---|---|---|---|---|",
    ]
    bycat = collections.defaultdict(list)
    for s in S:
        bycat[s["category"]].append(s)
    for c, ss in sorted(bycat.items()):
        sr = [s for s in ss if any(x is not None for x in s["semantic"])]
        L.append(
            f"| {c} | {len(ss)} "
            f"| {pct(sum(s['seq_ok'] for s in ss), len(ss))} "
            f"| {pct(sum(s['first_ok'] for s in ss), len(ss))} "
            f"| {pct(sum(s['semantic_ok'] for s in sr), len(sr))} "
            f"| {pct(sum(s['outcome'] == 'success' for s in ss), len(ss))} |"
        )
    L += [
        "",
        "## Per task",
        "",
        "| Task | Sel | Outcomes | Tools (rep 0) |",
        "|---|---|---|---|",
    ]
    bytask = collections.defaultdict(list)
    for s in S:
        bytask[s["task_id"]].append(s)
    for t, ss in sorted(bytask.items()):
        o = collections.Counter(s["outcome"] for s in ss)
        L.append(
            f"| {t} | {sum(s['seq_ok'] for s in ss)}/{len(ss)} | "
            + ", ".join(f"{k}:{v}" for k, v in o.items())
            + f" | {' > '.join(ss[0]['tools']) or '-'} |"
        )
    errs = collections.Counter(
        re.sub(r"\d+", "#", e)[:90] for s in S for e in s["exec_errors"]
    )
    if errs:
        L += ["", "## Execution errors", ""]
        L += [f"- {v} x {k}" for k, v in errs.most_common(15)]
    open(base + ".summary.md", "w").write("\n".join(L) + "\n")

    # compact LaTeX rows for the manuscript table
    T = [
        r"% generated by score_toolsel_bench.py",
        r"Category & Runs & Tool selection & First tool & Valid calls & "
        r"Success \\",
        r"\hline",
    ]
    for c, ss in sorted(bycat.items()):
        sr = [s for s in ss if any(x is not None for x in s["semantic"])]
        T.append(
            f"{c} & {len(ss)} & {sum(s['seq_ok'] for s in ss)}/{len(ss)}"
            f" & {sum(s['first_ok'] for s in ss)}/{len(ss)}"
            f" & {sum(s['arg_valid'] for s in ss)}/"
            f"{sum(s['syntax']['n'] for s in ss)}"
            f" & {sum(s['outcome'] == 'success' for s in ss)}/{len(ss)}"
            r" \\"
        )
    T.append(r"\hline")
    T.append(
        f"All & {n} & {k_seq}/{n} & "
        f"{sum(s['first_ok'] for s in S)}/{n} & "
        f"{sum(s['arg_valid'] for s in S)}/{ncalls} & "
        f"{oc['success']}/{n} " + r"\\"
    )
    open(base + ".table.tex", "w").write("\n".join(T) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
