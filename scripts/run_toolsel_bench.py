"""Run the AGAPI tool-selection benchmark and log every tool call.

Uses the stock AGAPIAgent loop (gpt-oss-20b, 15 iterations, 20-message
context, 10k-char tool-output truncation) and records, for every LLM turn,
the raw tool calls the model emitted (name and argument string exactly as
returned) plus the parsed arguments, execution result and any error.

The API key is read from $AGAPI_KEY or from ~/.config/agapi/key.

Dispatch modes
  full   (default) every tool advertised in TOOLS_SCHEMA is routed to its
         implementation in agapi.agents.functions.
  stock  the dispatch table inside AGAPIAgent._execute_function as shipped;
         in agapi develop@661a6de it omits 12 of the 29 advertised tools,
         which then return "Unknown function".

Example
  python run_toolsel_bench.py --reps 3 --workers 3 --out results/run1.jsonl
"""

import argparse
import asyncio
import copy
import inspect
import json
import os
import re
import subprocess
import sys
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

import agapi
import agapi.agents.functions as F
from agapi.agents.agent import AGAPIAgent
from agapi.agents.config import AgentConfig
from agapi.agents.schema import TOOLS_SCHEMA

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA = {t["function"]["name"]: t["function"] for t in TOOLS_SCHEMA}
STRIP_KEYS = {"image_base64", "pdb_structure", "trajectory", "frames"}
_lock = threading.Lock()
_pace_lock = threading.Lock()
_last_call = [0.0]
PACE = [0.3]  # min seconds between any two tool calls, across workers


def pace():
    """Space tool calls so parallel workers sharing one key do not trip
    the platform's per-key throttle; the agent's own behaviour is
    unchanged."""
    with _pace_lock:
        wait = _last_call[0] + PACE[0] - time.time()
        if wait > 0:
            time.sleep(wait)
        _last_call[0] = time.time()


def api_key():
    k = os.environ.get("AGAPI_KEY", "").strip()
    if not k:
        p = os.path.expanduser("~/.config/agapi/key")
        if os.path.exists(p):
            k = open(p).read().strip()
    if not k or k == "sk-":
        sys.exit("No API key: set AGAPI_KEY or write ~/.config/agapi/key")
    return k


def short(x, n=300):
    """Compact copy of arguments/results for the log."""
    if isinstance(x, str):
        return x if len(x) <= n else x[:n] + f"...[+{len(x) - n} chars]"
    if isinstance(x, dict):
        return {
            k: ("<stripped>" if k in STRIP_KEYS else short(v, n))
            for k, v in x.items()
            if k != "api_client"
        }
    if isinstance(x, list):
        out = [short(v, n) for v in x[:20]]
        if len(x) > 20:
            out.append(f"...[+{len(x) - 20} items]")
        return out
    return x


def clean_name(name):
    return name.split("<|")[0].split("|>")[0].strip()


def schema_issues(name, args):
    """Static validity of a call against the advertised JSON schema."""
    fn = SCHEMA.get(name)
    if fn is None:
        return ["unknown_tool"]
    if not isinstance(args, dict):
        return ["args_not_object"]
    props = fn["parameters"].get("properties", {})
    issues = []
    for r in fn["parameters"].get("required", []):
        if r not in args or args[r] in (None, ""):
            issues.append(f"missing:{r}")
    tmap = {
        "string": str,
        "number": (int, float),
        "integer": int,
        "boolean": bool,
        "array": list,
        "object": dict,
    }
    for k, v in args.items():
        if k not in props:
            issues.append(f"unknown_arg:{k}")
            continue
        t = props[k].get("type")
        if isinstance(t, str) and t in tmap and v is not None:
            if t in ("number", "integer") and isinstance(v, bool):
                issues.append(f"type:{k}")
            elif not isinstance(v, tmap[t]):
                issues.append(f"type:{k}")
    return issues


class LoggingAgent(AGAPIAgent):
    def __init__(
        self,
        *a,
        dispatch="full",
        llm_base=None,
        llm_key=None,
        no_temperature=False,
        **kw,
    ):
        super().__init__(*a, **kw)
        self.dispatch = dispatch
        self.no_temperature = no_temperature
        if llm_base:  # LLM served directly (vLLM); tools still on API_BASE
            from openai import AsyncOpenAI

            self.openai_client = AsyncOpenAI(
                base_url=llm_base, api_key=llm_key or "EMPTY"
            )
        self.trace = []  # one entry per LLM turn
        self.exec_log = []  # one entry per executed call
        create = self.openai_client.chat.completions.create

        async def logged_create(**params):
            if self.no_temperature:  # models that reject sampling params
                params.pop("temperature", None)
            t0 = time.time()
            resp = await create(**params)
            m = resp.choices[0].message
            calls = []
            for tc in m.tool_calls or []:
                raw_args = tc.function.arguments
                try:
                    parsed = json.loads(raw_args)
                    ok = True
                except Exception:
                    parsed, ok = None, False
                name = clean_name(tc.function.name)
                calls.append(
                    dict(
                        raw_name=tc.function.name,
                        name=name,
                        name_malformed=name != tc.function.name,
                        raw_args=short(raw_args, 600),
                        json_ok=ok,
                        args=short(parsed),
                        schema_issues=(
                            schema_issues(name, parsed) if ok else ["bad_json"]
                        ),
                    )
                )
            self.trace.append(
                dict(
                    turn=len(self.trace) + 1,
                    secs=round(time.time() - t0, 2),
                    content=short(m.content or "", 400),
                    calls=calls,
                    finish=resp.choices[0].finish_reason,
                    usage=(
                        dict(
                            prompt=resp.usage.prompt_tokens,
                            completion=resp.usage.completion_tokens,
                        )
                        if getattr(resp, "usage", None)
                        else None
                    ),
                )
            )
            return resp

        self.openai_client.chat.completions.create = logged_create

    def _execute_function(self, function_name, function_args):
        name = clean_name(function_name)
        entry = dict(name=name, args=short(copy.copy(function_args)))
        pace()
        t0 = time.time()
        try:
            if self.dispatch == "stock":
                res = super()._execute_function(function_name, function_args)
            else:
                fn = getattr(F, name, None) if name in SCHEMA else None
                if fn is None:
                    res = {"error": f"Unknown function: '{name}'"}
                else:
                    function_args["api_client"] = self.agapi_client
                    res = fn(**function_args)
            entry["error"] = (
                res.get("error") if isinstance(res, dict) else None
            )
            entry["result"] = short(res, 200)
            return res
        except Exception as e:
            entry["error"] = f"EXCEPTION {type(e).__name__}: {e}"
            raise  # stock loop turns this into "Error: ..." and stops
        finally:
            entry["secs"] = round(time.time() - t0, 2)
            self.exec_log.append(entry)


# Outages only. HTTP 429 ("Please wait 0.1s between queries") is a
# per-key throttle the agent also meets in normal use; it is scored as a
# rate-limit error, not retried.
INFRA = re.compile(
    r"(API error \((50[234])\)|Back shortly|Under maintenance|"
    r"Connection(Error| refused| reset)|Read timed out|"
    r"Service Unavailable|Bad Gateway|Model not found)",
    re.I,
)


def is_infra(rec):
    """True when the platform, not the agent, failed the run.

    Only the harness error and the tool errors are inspected. The model's
    own answer is deliberately excluded: a model that explains an outage
    in prose ("the server returned a 502 Bad Gateway") would otherwise
    have its run discarded as an outage it merely described.
    """
    blob = " ".join(
        [str(rec.get("harness_error") or "")]
        + [str(e.get("error") or "") for e in rec["executions"]]
    )
    return bool(INFRA.search(blob))


def run_one(task, rep, args, key):
    """Run once; repeat if the platform (not the agent) failed."""
    for attempt in range(args.infra_retries + 1):
        rec = _run_one(task, rep, args, key)
        rec["attempt"] = attempt
        rec["infra_error"] = is_infra(rec)
        if not rec["infra_error"]:
            break
        time.sleep(args.infra_wait)
    return rec


def llm_key(args):
    """Key for --llm-base, read from a file so it never appears in argv."""
    if not args.llm_key_file:
        return None
    return open(os.path.expanduser(args.llm_key_file)).read().strip()


def _run_one(task, rep, args, key):
    agent = LoggingAgent(
        api_key=key,
        model=args.model,
        temperature=args.temperature,
        dispatch=args.dispatch,
        llm_base=args.llm_base,
        llm_key=llm_key(args),
        no_temperature=args.no_temperature,
    )
    t0 = time.time()
    err = None
    try:

        async def go():
            try:
                return await agent.query(task["prompt"], verbose=False)
            finally:
                await agent.openai_client.close()

        final = asyncio.run(go())
    except Exception:
        final, err = None, traceback.format_exc(limit=3)
    return dict(
        task_id=task["id"],
        rep=rep,
        model=args.model,
        temperature=None if args.no_temperature else args.temperature,
        dispatch=args.dispatch,
        elapsed_s=round(time.time() - t0, 1),
        n_turns=len(agent.trace),
        hit_max_iter=final == "Query completed.",
        final=final,
        harness_error=err,
        turns=agent.trace,
        executions=agent.exec_log,
        ts=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )


def git_rev(path):
    try:
        return subprocess.check_output(
            ["git", "-C", path, "rev-parse", "--short", "HEAD"], text=True
        ).strip()
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", default=os.path.join(HERE, "tasks.json"))
    ap.add_argument(
        "--out", default=os.path.join(HERE, "results", "runs.jsonl")
    )
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--model", default=AgentConfig.DEFAULT_MODEL)
    ap.add_argument(
        "--temperature", type=float, default=AgentConfig.DEFAULT_TEMPERATURE
    )
    ap.add_argument("--dispatch", choices=["full", "stock"], default="full")
    ap.add_argument(
        "--llm-base",
        default=None,
        help="OpenAI-compatible base URL for the LLM only, "
        "e.g. http://localhost:8889/v1 (tools stay on atomgpt.org)",
    )
    ap.add_argument(
        "--llm-key-file",
        default=None,
        help="file holding the API key for --llm-base (e.g. OpenAI)",
    )
    ap.add_argument(
        "--no-temperature",
        action="store_true",
        help="do not send temperature (e.g. Claude Opus 5.5 rejects it)",
    )
    ap.add_argument("--only", nargs="*", help="task ids to run")
    ap.add_argument(
        "--infra-retries",
        type=int,
        default=4,
        help="re-run a task this often after 5xx/outage errors",
    )
    ap.add_argument("--infra-wait", type=float, default=120)
    ap.add_argument(
        "--pace",
        type=float,
        default=0.3,
        help="min seconds between tool calls (all workers)",
    )
    a = ap.parse_args()
    PACE[0] = a.pace

    tasks = json.load(open(a.tasks))
    if a.only:
        tasks = [t for t in tasks if t["id"] in a.only]
    for t in tasks:  # every expected tool must exist in the schema
        for path in t["paths"]:
            for slot in path:
                for tool in slot:
                    assert tool in SCHEMA, (t["id"], tool)
    key = api_key()

    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    done = set()
    if os.path.exists(a.out):  # resume
        for line in open(a.out):
            r = json.loads(line)
            # outage runs are redone (re-checked, so a widened INFRA applies)
            if not (r.get("infra_error") or is_infra(r)):
                done.add((r["task_id"], r["rep"]))
    meta = dict(
        agapi_version=getattr(agapi, "__version__", None),
        agapi_path=os.path.dirname(inspect.getfile(agapi)),
        agapi_git=git_rev(os.path.dirname(inspect.getfile(agapi))),
        api_base=AgentConfig.API_BASE,
        model=a.model,
        temperature=None if a.no_temperature else a.temperature,
        max_iterations=AgentConfig.DEFAULT_MAX_ITERATIONS,
        dispatch=a.dispatch,
        llm_base=a.llm_base,
        pace_s=a.pace,
        n_schema_tools=len(SCHEMA),
        started=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )
    with open(a.out.replace(".jsonl", ".meta.json"), "w") as f:
        json.dump(meta, f, indent=1)

    jobs = [
        (t, r)
        for r in range(a.reps)
        for t in tasks
        if (t["id"], r) not in done
    ]
    print(f"{len(jobs)} runs to do ({len(done)} already in {a.out})")
    with ThreadPoolExecutor(a.workers) as ex:
        futs = {
            ex.submit(run_one, t, r, a, key): (t["id"], r) for t, r in jobs
        }
        for i, fu in enumerate(as_completed(futs), 1):
            rec = fu.result()
            with _lock, open(a.out, "a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            tools = [c["name"] for tu in rec["turns"] for c in tu["calls"]]
            print(
                f"[{i}/{len(jobs)}] {rec['task_id']} r{rec['rep']} "
                f"{rec['elapsed_s']}s {tools}"
                + (" HARNESS_ERR" if rec["harness_error"] else "")
                + (" INFRA" if rec["infra_error"] else ""),
                flush=True,
            )


if __name__ == "__main__":
    main()
