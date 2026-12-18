"""Write ../SI.tex: the tool-selection benchmark as Supplementary Information.

Tables come straight from tasks.json and the scored runs, so the SI cannot
drift from the data. Usage: python make_si.py  (from anywhere)
"""

import json
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "SI.tex")
# archive of this folder (figshare; reserved DOI, public on acceptance)
ARCHIVE_DOI = "10.6084/m9.figshare.35310280"
# the prompt shown in Fig. 3 of the paper
FIG3_TASK = "W03"
# column order used throughout the paper
MODELS = [
    ("gpt-oss-20b", "results/runs.scored.json"),
    ("Gemma-4-26B", "results/gemma4/runs.scored.json"),
    ("Qwen4-35B-A3B", "results/qwen4/runs.scored.json"),
    ("Claude Haiku 5.5", "results/haiku55/runs.scored.json"),
    # run later, with agapi 806fcfb and the relaxation endpoints repaired
    ("DeepSeek-V4.1-Flash", "results/deepseek/runs.scored.json"),
]
# the four models run together with agapi 661a6de (Table S6)
ORIG_MODELS = MODELS[:4]
# the same task set re-run with every tool repair in place (agapi df03576);
# Gemma-4-26B was not re-run, its serving engine having been retired
FIXED_DIR = "results/rerun_df03576"
FIXED_MODELS = [
    ("gpt-oss-20b", FIXED_DIR + "/gptoss/runs.scored.json"),
    ("Qwen4-35B-A3B", FIXED_DIR + "/qwen4/runs.scored.json"),
    ("Claude Haiku 5.5", FIXED_DIR + "/haiku/runs.scored.json"),
    ("DeepSeek-V4.1-Flash", FIXED_DIR + "/deepseek/runs.scored.json"),
]
CAT_ORDER = [
    "Explore",
    "Predict",
    "Characterize",
    "Build",
    "Workflow",
    "Apply",
    "Validate",
    "Off-topic",
]
OUTCOME_GROUP = {
    "success": "success",
    "wrong_tool": "selection",
    "incomplete_sequence": "selection",
    "stopped_to_ask": "selection",
    "asked_clarification": "selection",
    "iteration_limit": "selection",
    "answered_without_tools": "selection",
    "unneeded_tool_call": "selection",
    "invalid_call_aborted_run": "arguments",
    # a tool raised (e.g. unexpected keyword) and the client ended the run
    "execution_error_aborted_run": "arguments",
    "required_step_failed_bad_argument": "arguments",
    "wrong_argument_value": "arguments",
    "required_step_failed_tool_error": "backend",
    "required_step_failed_rate_limit": "backend",
    "wrong_final_answer": "answer",
    "client_context_error": "client",
}


def esc(s):
    rep = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
        "<": r"\textless{}",
        ">": r"\textgreater{}",
    }
    return "".join(rep.get(c, c) for c in s)


def tool(name):
    return r"\texttt{" + esc(name).replace(r"\_", r"\_\allowbreak{}") + "}"


def prompt_text(p):
    """Inline a prompt; replace an embedded POSCAR by a short note."""
    head, sep, body = p.partition("\n\n")
    if sep and body.strip():
        lines = body.strip().splitlines()
        title = lines[0].strip()
        return esc(head.strip()) + (
            r" \emph{[POSCAR, %d lines, title ``%s'']}"
            % (len(lines), esc(title))
        )
    words = " ".join(x.strip() for x in p.splitlines()).split(" ")
    words = [
        (
            (r"\emph{[%d-residue sequence]}" % len(x))
            if len(x) > 40 and x.isalpha() and x.isupper()
            else esc(x)
        )
        for x in words
    ]
    return " ".join(words)


def paths_text(paths):
    alts = []
    for path in paths:
        steps = [
            r" $|$ ".join(tool(t) for t in slot) if slot else "--"
            for slot in path
        ]
        alts.append(r" $\rightarrow$ ".join(steps) or r"\emph{no tool}")
    return r" \newline \textbf{or} ".join(alts)


def checks_text(t):
    def val(v):
        if isinstance(v, list):
            return ", ".join(esc(str(x)) for x in v)
        v = str(v)
        return "the given sequence" if len(v) > 24 else esc(v)

    out = []
    for c in t.get("arg_checks") or []:
        a, op, v = esc(c["arg"]), c["op"], c["value"]
        if op == "eq_ci":
            out.append("%s = %s" % (a, val(v)))
        elif op == "list_eq":
            out.append("%s = [%s]" % (a, val(v)))
        elif op == "contains_any_ci":
            out.append("%s mentions %s" % (a, " or ".join(map(esc, v))))
        elif op == "contains_all_ci" and c["arg"] == "*":
            out.append("arguments mention %s" % val(v))
        elif op == "contains_all_ci":
            out.append("%s mentions %s" % (a, val(v)))
        elif op == "covers_ci":
            out.append("calls cover %s = %s" % (a, val(v)))
        elif op == "approx":
            out.append(r"%s $\approx$ %s" % (a, val(v)))
        elif op == "approx_if_present":
            out.append(r"%s $\approx$ %s if given" % (a, val(v)))
        else:
            out.append("%s %s %s" % (a, esc(op), val(v)))
    if t.get("answer_re"):
        out.append("final answer checked")
    return "; ".join(out) or "--"


def heads(w, row):
    """Header on every page; the caption only on the first."""
    w(row + r" \endfirsthead")
    w(row + r" \endhead")


def compress(tools):
    """Collapse consecutive repeats: a, a, b -> a (x2), b."""
    out = []
    for t in tools:
        if out and out[-1][0] == t:
            out[-1][1] += 1
        else:
            out.append([t, 1])
    return r" $\rightarrow$ ".join(
        tool(t) + (r"\,($\times$%d)" % n if n > 1 else "") for t, n in out
    )


def fig3_runs(w, tasks, scored):
    """Section S6: every recorded run of the Fig. 3 prompt."""
    t = next(x for x in tasks if x["id"] == FIG3_TASK)
    runs = [
        (name, s)
        for name, _ in ORIG_MODELS
        for s in sorted(scored[name], key=lambda s: s["rep"])
        if s["task_id"] == FIG3_TASK
    ]
    n_sel = sum(s["seq_ok"] for _, s in runs)
    n_ok = sum(s["outcome"] == "success" for _, s in runs)
    relax = {"alignn_ff_relax", "alignn_ff_optimize"}
    n_relax = sum(bool(relax & set(s["tools"])) for _, s in runs)
    ok_txt = "no run" if n_ok == 0 else "%d runs" % n_ok
    w(r"\section{Recorded runs of the Fig.~\ref{fig:workflow} workflow}")
    w(
        r"Fig.~\ref{fig:workflow} is a schematic. Its prompt, \emph{``%s''} "
        r"is benchmark task %s, and Table~\ref{tbl:si_fig3} lists every "
        r"recorded run of it, with the tools called in order. An acceptable "
        r"tool sequence was chosen in %d of %d runs, and %s succeeded end "
        r"to end. The relaxation step was reached in %d runs, but in each "
        r"of them at least one required endpoint (relaxation, band "
        r"structure or XRD) returned an error at the time of testing "
        r"(Table~\ref{tbl:si_err}). The reference-checking step of the "
        r"figure is offered only through the MCP Validate tool, not through "
        r"the AGAPI client, so it is not part of this task."
        % (
            esc(t["prompt"]),
            FIG3_TASK,
            n_sel,
            len(runs),
            ok_txt,
            n_relax,
        )
    )
    w(r"{\scriptsize")
    w(r"\begin{longtable}{@{}p{2.0cm} c P{10.4cm} c P{2.6cm}@{}}")
    w(
        r"\caption{Recorded runs of task %s, the prompt of "
        r"Fig.~\ref{fig:workflow}. Repeated consecutive calls are shown "
        r"once with a count. Sel.\ = acceptable tool sequence.}"
        r"\label{tbl:si_fig3}\\" % FIG3_TASK
    )
    heads(
        w,
        r"\hline Model & Run & Tools called & Sel. & Outcome \\ \hline",
    )
    w(r"\hline \endfoot")
    for name, s in runs:
        w(
            "%s & %d & %s & %s & %s \\\\"
            % (
                esc(name),
                s["rep"] + 1,
                compress(s["tools"]),
                "yes" if s["seq_ok"] else "no",
                esc(s["outcome"].replace("_", " ")),
            )
        )
    w(r"\end{longtable}}")
    fig3_rerun(w)


NUM = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}


def fig3_rerun(w):
    """The Fig. 3 prompt after the tool repairs (agapi df03576)."""
    runs = []
    for name, rel in FIXED_MODELS:
        S = json.load(open(os.path.join(HERE, rel)))
        runs += [
            (name, s)
            for s in sorted(S, key=lambda s: s["rep"])
            if s["task_id"] == FIG3_TASK
        ]
    n_ok = {
        name: sum(s["outcome"] == "success" for n, s in runs if n == name)
        for name, _ in FIXED_MODELS
    }
    n_runs = {
        name: sum(n == name for n, _ in runs) for name, _ in FIXED_MODELS
    }
    before = {}
    for name, rel in FIXED_MODELS:
        S = json.load(open(os.path.join(HERE, dict(MODELS)[name])))
        before[name] = sum(
            s["outcome"] == "success" for s in S if s["task_id"] == FIG3_TASK
        )
    w(
        r"The workflow of Fig.~\ref{fig:workflow} is task %s, and it was the "
        r"task the tool defects hurt most: before the repairs it failed in "
        r"all three runs of every model except DeepSeek-V4.1-Flash, which "
        r"had already been measured with the relaxation client corrected. "
        r"The failing step was the force-field relaxation, reached only "
        r"after four or more correct calls. Table~\ref{tbl:si_fig3_rerun} "
        r"lists the runs of this task in the repaired condition (agapi "
        r"df03576). All %s %s and all %s %s runs completed the workflow end "
        r"to end: they selected a stable wide-gap oxide (MgO, "
        r"Al$_2$O$_3$ or Ga$_2$O$_3$), relaxed it, and computed its band "
        r"structure and XRD pattern. %s of %s DeepSeek-V4.1-Flash runs "
        r"completed it, the third stopping at a transient relaxation error "
        r"inside a thirteen-call sequence. All %s gpt-oss-20b runs still "
        r"failed, two by stopping to ask the user and one at an argument "
        r"error in \texttt{list\_jarvis\_columns} that the client raises "
        r"instead of returning to the model (Section~5)."
        % (
            FIG3_TASK,
            NUM[n_runs["Qwen4-35B-A3B"]],
            "Qwen4-35B-A3B",
            NUM[n_runs["Claude Haiku 5.5"]],
            "Claude Haiku 5.5",
            NUM[n_ok["DeepSeek-V4.1-Flash"]].capitalize(),
            NUM[n_runs["DeepSeek-V4.1-Flash"]],
            NUM[n_runs["gpt-oss-20b"]],
        )
    )
    assert n_ok["Qwen4-35B-A3B"] == n_runs["Qwen4-35B-A3B"]
    assert n_ok["Claude Haiku 5.5"] == n_runs["Claude Haiku 5.5"]
    assert n_ok["gpt-oss-20b"] == 0
    assert before["Qwen4-35B-A3B"] == 0
    assert before["Claude Haiku 5.5"] == 0
    w(r"{\scriptsize")
    w(r"\begin{longtable}{@{}p{2.0cm} c P{10.4cm} c P{2.6cm}@{}}")
    w(
        r"\caption{Runs of task %s after the tool repairs (agapi "
        r"df03576). "
        r"Columns as in Table~\ref{tbl:si_fig3}.}"
        r"\label{tbl:si_fig3_rerun}\\" % FIG3_TASK
    )
    heads(
        w,
        r"\hline Model & Run & Tools called & Sel. & Outcome \\ \hline",
    )
    w(r"\hline \endfoot")
    for name, s in runs:
        w(
            "%s & %d & %s & %s & %s \\\\"
            % (
                esc(name),
                s["rep"] + 1,
                compress(s["tools"]),
                "yes" if s["seq_ok"] else "no",
                esc(s["outcome"].replace("_", " ")),
            )
        )
    w(r"\end{longtable}}")


def fixed_results(w, tasks):
    """Per-task results after the tool repairs (agapi df03576)."""
    S = {
        name: json.load(open(os.path.join(HERE, rel)))
        for name, rel in FIXED_MODELS
    }
    gain = []
    for name, rel in FIXED_MODELS:
        before = json.load(open(os.path.join(HERE, dict(MODELS)[name])))
        b = sum(s["outcome"] == "success" for s in before)
        a = sum(s["outcome"] == "success" for s in S[name])
        gain.append((name, b, len(before), a, len(S[name])))
    w(
        r"Table~\ref{tbl:si_fixed} lists the per-task outcome of the second "
        r"condition, in which the four client and endpoint defects of "
        r"Section~S1 were repaired and the task set was run again "
        r"unchanged. End-to-end success rose from "
        + ", ".join(
            r"%d/%d to %d/%d (%s)" % (b, nb, a, na, esc(n))
            for n, b, nb, a, na in gain
        )
        + r". The three protein-folding runs fail for every model because "
        r"the upstream service was withdrawn, and are the only backend "
        r"failure common to all four."
    )
    w("")
    w(r"{\scriptsize")
    w(r"\begin{longtable}{@{}l " + "c c " * len(FIXED_MODELS) + "@{}}")
    w(
        r"\caption{Per-task results after the tool repairs (agapi df03576), "
        r"out of 3 runs each: correct selection and end-to-end success. "
        r"Gemma-4-26B was not re-run.}"
        r"\label{tbl:si_fixed}\\"
    )
    heads(
        w,
        r"\hline & "
        + " & ".join(
            r"\multicolumn{2}{c}{%s}" % esc(n) for n, _ in FIXED_MODELS
        )
        + r" \\ Task & "
        + " & ".join("Sel. & Succ." for _ in FIXED_MODELS)
        + r" \\ \hline",
    )
    w(r"\hline \endfoot")
    for t in tasks:
        cells = []
        for name, _ in FIXED_MODELS:
            runs = [s for s in S[name] if s["task_id"] == t["id"]]
            cells.append(
                "%d & %d"
                % (
                    sum(s["seq_ok"] for s in runs),
                    sum(s["outcome"] == "success" for s in runs),
                )
            )
        w("%s & %s \\\\" % (esc(t["id"]), " & ".join(cells)))
    w(r"\hline")
    w(
        "All & %s \\\\"
        % " & ".join(
            "%d & %d"
            % (
                sum(s["seq_ok"] for s in S[n]),
                sum(s["outcome"] == "success" for s in S[n]),
            )
            for n, _ in FIXED_MODELS
        )
    )
    w(r"\hline\end{longtable}}")
    w("")


LAYERS = [
    (
        "L1",
        "Tool fidelity",
        "Does the tool return the correct value for a valid call?",
        "Agent-reported values against JARVIS-DFT; band gaps against the "
        "ALIGNN reference",
    ),
    (
        "L2",
        "Tool selection and arguments",
        "Does the agent pick an appropriate tool and pass valid, correctly "
        "unitized arguments?",
        r"Tool-selection benchmark of this work (Table~\ref{tbl:toolsel}, "
        r"Sections~S1--S4)",
    ),
    (
        "L3",
        "Execution success",
        "Does the multi-step workflow complete, over repeated trials and "
        "decoding temperatures?",
        r"End-to-end success in Table~\ref{tbl:toolsel}; four AGAPI "
        r"workflows run ten times each",
    ),
    (
        "L4",
        "Grounding",
        "Are the reported numbers traceable to tool outputs, not invented?",
        "Prompts scored for fabricated numerical values, with and without "
        "tools",
    ),
    (
        "L5",
        "Scientific correctness",
        "Is the final answer right against experiment or a higher-fidelity "
        "reference?",
        "Band gap, bulk modulus and dielectric constant against experiment",
    ),
    (
        "L6",
        "Error awareness",
        "Does the agent detect inconsistent or out-of-domain inputs?",
        "Prompts with deliberate inconsistencies",
    ),
]


def eval_layers(w):
    """Section S7: the evaluation layers used in the paper."""
    w(r"\section{Evaluation layers}")
    w(
        r"Section~\ref{sec:bench} proposes evaluating an agent in layers, "
        r"each measured separately, so that a failure can be traced to the "
        r"tool, to the agent's use of the tool, or to the science. "
        r"Table~\ref{tbl:si_layers} summarizes the layers; the measured "
        r"results for each are collected in Table~\ref{tbl:bench}. The "
        r"tool-selection benchmark of Sections~S1--S4 measures L2 directly "
        r"and L3 through end-to-end success. Benchmarks that grade only the "
        r"final result of a task combine L3 to L5 in a single pass or fail."
    )
    w(r"{\small")
    w(r"\begin{longtable}{@{}p{0.6cm} P{3.0cm} P{6.2cm} P{6.2cm}@{}}")
    w(
        r"\caption{Evaluation layers for scientific agents (see "
        r"Section~\ref{sec:bench}) and the evidence for AtomGPT.org listed "
        r"in Table~\ref{tbl:bench}.}\label{tbl:si_layers}\\"
    )
    heads(
        w,
        r"\hline Layer & Name & Question & Evidence for AtomGPT.org \\ "
        r"\hline",
    )
    w(r"\hline \endfoot")
    for lay, name, q, ev in LAYERS:
        w("%s & %s & %s & %s \\\\" % (lay, name, q, ev))
    w(r"\end{longtable}}")


def load_scored():
    res = {}
    for name, rel in MODELS:
        res[name] = json.load(open(os.path.join(HERE, rel)))
    return res


def main():
    tasks = json.load(open(os.path.join(HERE, "tasks.json")))
    scored = load_scored()
    L = []
    w = L.append
    w("% Generated by scripts/make_si.py -- edit the script, not this file.")
    w(r"\clearpage")
    w(r"\onecolumn")
    w(r"\setcounter{table}{0}")
    w(r"\renewcommand{\thetable}{S\arabic{table}}")
    w(r"\setcounter{section}{0}")
    w(r"\renewcommand{\thesection}{S\arabic{section}}")
    w(r"\section*{\textcolor{blue}{Supplementary Information}}")
    w(r"\addcontentsline{toc}{section}{Supplementary Information}")
    w(r"{\color{blue}")
    w(
        r"Sections~S1--S4 list the 42 tasks of the tool-selection benchmark "
        r"summarized in Table~\ref{tbl:toolsel} and Section~\ref{sec:bench}, "
        r"the acceptable tool sequences specified for each, and per-task "
        r"results for the five models. Section~S5 summarizes representative "
        r"applications and their roles, and Section~S6 lists the recorded "
        r"benchmark runs of the workflow shown in Fig.~\ref{fig:workflow}. "
        r"Section~S7 reports the same task set re-run after four client and "
        r"endpoint defects were repaired, and Section~S8 summarizes the "
        r"evaluation layers L1--L6 used in Section~\ref{sec:bench}. "
        r"Task definitions, the runner, the scoring script, this table "
        r"generator and the raw per-call logs are archived on figshare "
        r"(\href{https://doi.org/%s}{doi:%s})." % (ARCHIVE_DOI, ARCHIVE_DOI)
    )
    w("")
    w(r"\section{Protocol}")
    w(
        r"\textbf{Tasks and acceptable sequences.} Each task has one or more "
        r"acceptable tool sequences. A sequence is an ordered list of steps; "
        r"each step lists tools that are scientifically interchangeable for "
        r"it (separated by $|$ in Table~\ref{tbl:si_tasks}). A run is a "
        r"correct selection if the tools it called contain one acceptable "
        r"sequence as an ordered subsequence. Look-up tools that support a "
        r"step (\texttt{query\_by\_jid}, \texttt{list\_jarvis\_columns}, "
        r"and similar, listed per task in \texttt{tasks.json}) may be called "
        r"anywhere without penalty; any other tool outside every acceptable "
        r"sequence is counted as extraneous."
    )
    w("")
    w(
        r"\textbf{Argument validity.} Every tool call was logged as the model "
        r"emitted it, before execution. A call is well formed if its "
        r"arguments parse as JSON, the tool name exists, and the keys match "
        r"the tool schema (required keys present, no unknown keys). It has "
        r"valid arguments if, in addition, structured inputs are well formed "
        r"(a POSCAR must have a title line, a single scale factor and three "
        r"lattice vectors) and the tool did not reject the call because of "
        r"its arguments. Where a task fixes a value (last column of "
        r"Table~\ref{tbl:si_tasks}), that value was checked as well."
    )
    w("")
    w(
        r"\textbf{Execution.} Each task was run three times with "
        r"at most 15 iterations, through the AGAPI client loop (agapi commit "
        r"661a6de, 29 tool schemas); tools were executed against the public "
        r"AtomGPT.org API with at least 0.3\,s between calls. gpt-oss-20b "
        r"and Qwen4-35B-A3B were called through the AtomGPT.org "
        r"OpenAI-compatible endpoint and Gemma-4-26B directly from its vLLM "
        r"server on the same host. Runs lost to platform outages (HTTP 5xx, "
        r"or the model endpoint being briefly unavailable) were repeated; "
        r"two such runs occurred, both for Qwen4-35B-A3B. The open-weight "
        r"models were run at $T=0.1$. Claude Haiku 5.5 was called through "
        r"Anthropic's OpenAI-compatible API without a temperature, which "
        r"the model does not accept; its 126 runs cost US\$0.93. "
        r"DeepSeek-V4.1-Flash, an open-weight model, was added later. It "
        r"was served by an OpenAI-compatible engine split across two NVIDIA "
        r"DGX Spark systems, with reasoning at the server default (on, "
        r"high effort), and run at $T=0.1$ with agapi commit 806fcfb. That "
        r"commit corrects the \texttt{alignn\_ff\_optimize} client "
        r"(Section~S6), and the server-side relaxation endpoint had also "
        r"been repaired by then, so the relaxation step that failed for "
        r"the first four models could execute in its runs. No runs were "
        r"lost to outages."
    )
    w("")
    w(
        r"\textbf{Second condition: after the tool repairs.} The whole task "
        r"set was then run a second time with the same tasks, prompts and "
        r"models, and with four defects repaired (agapi commit df03576): "
        r"the \texttt{alignn\_ff\_optimize} and \texttt{alignn\_ff\_md} "
        r"clients sent form data to endpoints that expect JSON and could "
        r"not read their streamed replies; the server-side relaxation "
        r"endpoint raised an error of its own; and the DiffractGPT route "
        r"appended the chemical formula after the prompt's output marker, "
        r"which made the adapter emit element symbols until the token "
        r"budget ran out. The protein-folding task cannot be repaired: its "
        r"upstream service (ESMFold) was withdrawn, and the endpoint now "
        r"reports an error, so all three of its runs fail for every model. "
        r"Gemma-4-26B was not re-run, its serving engine having been "
        r"retired from the platform. Results are reported as panel~B of "
        r"Table~\ref{tbl:toolsel} and per task in "
        r"Table~\ref{tbl:si_fixed}. No runs were lost to outages."
    )
    w("")
    w(
        r"\textbf{Outcome of a run.} A run succeeds if it used an acceptable "
        r"sequence, every task-fixed value was correct, every required step "
        r"executed without error at least once, and, for the negative "
        r"control and off-topic tasks, the answer was correct. Otherwise its "
        r"first failure is attributed to \emph{selection or planning} (wrong "
        r"or missing tool, stopping to ask, iteration limit), "
        r"\emph{arguments} (an invalid call that ended the run, or a "
        r"required step rejected for its arguments) or the \emph{backend} (a "
        r"required step that returned an endpoint error or was rate limited). "
        r"Argument failures include runs ended by an exception that a tool "
        r"function raised on the model's arguments, for example an "
        r"unexpected keyword. A fourth class, \emph{client}, covers runs "
        r"that the AGAPI client itself ended: it keeps only the last 20 "
        r"messages of a conversation, and the cut can remove the assistant "
        r"turn that issued pending tool calls. Anthropic's API rejects such "
        r"a history, whereas the vLLM servers accept it. This ended three "
        r"Claude Haiku 5.5 runs."
    )
    w("")

    # ---- Table S1: tasks
    w(r"\section{Tasks}")
    w(r"{\scriptsize")
    w(
        r"\begin{longtable}{@{}p{0.55cm} p{1.25cm} P{6.4cm} P{6.0cm} "
        r"P{2.6cm}@{}}"
    )
    w(
        r"\caption{Benchmark tasks and expert-specified acceptable tool "
        r"sequences. Alternatives within a step are separated by $|$; "
        r"alternative sequences by \textbf{or}.}\label{tbl:si_tasks}\\"
    )
    head = (
        r"\hline ID & Category & Prompt & Acceptable tool sequence(s) & "
        r"Checked values \\ \hline"
    )
    w(head + r"\endfirsthead")
    w(head + r"\endhead")
    w(r"\hline \endfoot")
    for t in tasks:
        note = t.get("note")
        p = prompt_text(t["prompt"])
        if note:
            p += r" \newline \emph{Note: " + esc(note) + "}"
        w(
            "%s & %s & %s & %s & %s \\\\"
            % (
                t["id"],
                esc(t["category"]),
                p,
                paths_text(t["paths"]),
                checks_text(t),
            )
        )
    w(r"\end{longtable}}")
    w("")

    # ---- Table S2: per category
    w(r"\section{Results by category and by task}")
    w(r"{\scriptsize")
    w(r"\begin{longtable}{@{}l r " + "c c " * len(MODELS) + "@{}}")
    w(
        r"\caption{Correct tool selection (Sel.) and end-to-end success "
        r"(Succ.) by task category; runs out of 3 per task.}"
        r"\label{tbl:si_cat}\\"
    )
    heads(
        w,
        r"\hline & & "
        + " & ".join(r"\multicolumn{2}{c}{%s}" % esc(n) for n, _ in MODELS)
        + r" \\ "
        + r"Category & Runs & "
        + " & ".join("Sel. & Succ." for _ in MODELS)
        + r" \\ \hline",
    )
    tot = {n: [0, 0, 0] for n, _ in MODELS}
    for cat in CAT_ORDER:
        cells = []
        n_runs = None
        for name, _ in MODELS:
            S = [s for s in scored[name] if s["category"] == cat]
            n_runs = len(S)
            sel = sum(s["seq_ok"] for s in S)
            suc = sum(s["outcome"] == "success" for s in S)
            tot[name][0] += len(S)
            tot[name][1] += sel
            tot[name][2] += suc
            cells.append("%d & %d" % (sel, suc))
        w("%s & %d & %s \\\\" % (esc(cat), n_runs, " & ".join(cells)))
    w(r"\hline")
    w(
        "All & %d & %s \\\\"
        % (
            tot[MODELS[0][0]][0],
            " & ".join("%d & %d" % (v[1], v[2]) for v in tot.values()),
        )
    )
    w(r"\hline\end{longtable}}")
    w("")

    # ---- Table S3: per task
    w(r"{\scriptsize")
    w(r"\begin{longtable}{@{}l " + "c c p{1.75cm} " * len(MODELS) + "@{}}")
    w(
        r"\caption{Per-task results (out of 3 runs): correct selection, "
        r"success, and the outcome of failed runs (sel.\ = selection or "
        r"planning, arg.\ = arguments, back.\ = backend, client = ended "
        r"by the AGAPI client).}"
        r"\label{tbl:si_task}\\"
    )
    heads(
        w,
        r"\hline & "
        + " & ".join(r"\multicolumn{3}{c}{%s}" % esc(n) for n, _ in MODELS)
        + r" \\ "
        + r"Task & "
        + " & ".join("Sel. & Succ. & Failures" for _ in MODELS)
        + r" \\ \hline",
    )
    w(r"\hline \endfoot")
    short = {
        "selection": "sel.",
        "arguments": "arg.",
        "backend": "back.",
    }
    for t in tasks:
        cells = []
        for name, _ in MODELS:
            S = [s for s in scored[name] if s["task_id"] == t["id"]]
            sel = sum(s["seq_ok"] for s in S)
            suc = sum(s["outcome"] == "success" for s in S)
            fails = Counter(
                OUTCOME_GROUP.get(s["outcome"], s["outcome"])
                for s in S
                if s["outcome"] != "success"
            )
            ftxt = ", ".join(
                "%s %d" % (short.get(k, esc(k)), v)
                for k, v in sorted(fails.items())
            )
            cells.append("%d & %d & %s" % (sel, suc, ftxt or "--"))
        w("%s & %s \\\\" % (t["id"], " & ".join(cells)))
    w(r"\end{longtable}}")
    w("")

    # ---- Table S4: execution errors by tool
    w(r"\section{Execution errors by tool}")
    w(
        r"Table~\ref{tbl:si_err} counts executed calls that returned an "
        r"error, by tool and model. The molecular-dynamics endpoint, "
        r"protein folding and DiffractGPT returned errors on valid input "
        r"for every model. The force-field relaxation endpoints did so for "
        r"the first four models; they had been repaired before the "
        r"DeepSeek-V4.1-Flash runs, which used the corrected client. Most "
        r"other errors are rate limiting, which the model usually recovered "
        r"from by retrying."
    )
    errs = {n: defaultdict(Counter) for n, _ in MODELS}
    for name, _ in MODELS:
        for s in scored[name]:
            # exec_errors are "tool: message", parallel to exec_err_cls
            for msg, cls in zip(s["exec_errors"], s["exec_err_cls"]):
                errs[name][msg.split(":", 1)[0]][cls] += 1
    tools_all = sorted(
        {k for n in errs for k in errs[n]},
        key=lambda k: -sum(sum(errs[n][k].values()) for n in errs),
    )
    w(r"{\scriptsize")
    w(r"\begin{longtable}{@{}l " + "p{2.6cm} " * len(MODELS) + "@{}}")
    w(
        r"\caption{Executed calls returning an error, by tool, with cause "
        r"(arg = argument rejected, tool = endpoint error on input that "
        r"was not flawed, rate = rate limit, no\_data = valid query with no "
        r"result).}\label{tbl:si_err}\\"
    )
    heads(
        w,
        r"\hline Tool & "
        + " & ".join(esc(n) for n, _ in MODELS)
        + r" \\ \hline",
    )
    w(r"\hline \endfoot")
    for k in tools_all:
        cells = []
        for name, _ in MODELS:
            c = errs[name].get(k)
            cells.append(
                ", ".join("%s %d" % (esc(a), b) for a, b in sorted(c.items()))
                if c
                else "--"
            )
        w("%s & %s \\\\" % (tool(k), " & ".join(cells)))
    w(r"\end{longtable}}")
    w("")
    w(r"\input{SI_apps}")  # hand-written: Section S5, Table S5
    w("")
    fig3_runs(w, tasks, scored)
    w(r"\section{Results after the tool repairs}")
    fixed_results(w, tasks)
    eval_layers(w)
    w("}")  # end color
    open(OUT, "w").write("\n".join(L) + "\n")
    print("wrote", os.path.normpath(OUT))


if __name__ == "__main__":
    main()
