"""Run the MCP subset of the tool-selection benchmark.

The LLM sees the six category tools of the AtomGPT.org MCP server
(https://atomgpt.org/mcp) and nothing else; every call goes to the server
through the official MCP Python client. The loop keeps the whole
conversation (no trimming), allows at most 15 LLM turns, and logs every
call as the model emitted it, with the server's reply.

Usage: python run_mcp_bench.py --model rtx.qwen4-35b-a3b \
           --out results/mcp_qwen4/runs.jsonl
The AtomGPT.org key is read from $AGAPI_KEY or ~/.config/agapi/key and is
used for both the MCP server and the LLM endpoint.
"""

import argparse
import asyncio
import json
import os
import time
from datetime import datetime, timezone

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from openai import AsyncOpenAI

from mcp_tasks import MCP_TASKS

HERE = os.path.dirname(os.path.abspath(__file__))
MCP_URL = "https://atomgpt.org/mcp"
LLM_BASE = "https://atomgpt.org/api"
MAX_RESULT = 12000  # characters of a tool result passed back to the model
SYSTEM = (
    "You are a materials-science assistant. You can call the AtomGPT.org "
    "tools. Use them whenever a question needs data or a calculation, "
    "and answer from their results."
)


def api_key():
    k = os.environ.get("AGAPI_KEY", "").strip()
    if not k:
        k = open(os.path.expanduser("~/.config/agapi/key")).read().strip()
    return k


def short(x, n=400):
    s = x if isinstance(x, str) else json.dumps(x)
    return s if len(s) <= n else s[:n] + "...[%d chars]" % len(s)


def compact(text):
    """Re-serialize JSON without indentation; keep other text as is."""
    try:
        return json.dumps(json.loads(text), separators=(",", ":"))
    except ValueError:
        return text


def status_of(text):
    try:
        d = json.loads(text)
    except ValueError:
        return None, None
    if isinstance(d, dict) and "status_code" in d:
        det = d.get("result")
        if isinstance(det, dict):
            det = det.get("detail", det.get("error"))
        return d["status_code"], det
    return None, None


async def create_retry(llm, tries=4, wait=60, **kw):
    """Retry transient LLM-endpoint failures (model reloading, 5xx)."""
    for i in range(tries):
        try:
            return await llm.chat.completions.create(**kw)
        except Exception as e:
            msg = str(e)
            transient = (
                "Model not found" in msg
                or "Error code: 5" in msg
                or "timed out" in msg.lower()
                or "Connection" in msg
            )
            if not transient or i == tries - 1:
                raise
            await asyncio.sleep(wait)


async def run_one(task, rep, a, key, tools_oa, instructions):
    sysmsg = SYSTEM + ("\n\n" + instructions if instructions else "")
    msgs = [
        {"role": "system", "content": sysmsg},
        {"role": "user", "content": task["prompt"]},
    ]
    llm = AsyncOpenAI(
        base_url=a.llm_base, api_key=key if a.llm_base == LLM_BASE else "EMPTY"
    )
    turns, final, err = [], None, None
    t0 = time.time()
    hdr = {"Authorization": "Bearer " + key}
    try:
        async with streamablehttp_client(MCP_URL, headers=hdr) as (r, w, _):
            async with ClientSession(r, w) as s:
                await s.initialize()
                for _ in range(a.max_turns):
                    t1 = time.time()
                    resp = await create_retry(
                        llm,
                        model=a.model,
                        messages=msgs,
                        tools=tools_oa,
                        tool_choice="auto",
                        temperature=a.temperature,
                    )
                    m = resp.choices[0].message
                    turn = dict(
                        secs=round(time.time() - t1, 1),
                        content=short(m.content or ""),
                        calls=[],
                        usage=(
                            dict(
                                prompt=resp.usage.prompt_tokens,
                                completion=resp.usage.completion_tokens,
                            )
                            if resp.usage
                            else None
                        ),
                    )
                    turns.append(turn)
                    if not m.tool_calls:
                        final = m.content or ""
                        break
                    msgs.append(m.model_dump(exclude_none=True))
                    for tc in m.tool_calls:
                        c = dict(tool=tc.function.name)
                        try:
                            args = json.loads(tc.function.arguments or "{}")
                            c["json_ok"] = True
                        except ValueError:
                            args, c["json_ok"] = None, False
                        c["app"] = (args or {}).get("app") or ""
                        c["params"] = (args or {}).get("params")
                        c["raw_args"] = short(tc.function.arguments, 600)
                        t2 = time.time()
                        if not c["json_ok"]:
                            text, is_err = "Error: arguments not JSON", True
                        else:
                            try:
                                res = await s.call_tool(c["tool"], args)
                                text = "".join(
                                    getattr(x, "text", "") for x in res.content
                                )
                                is_err = bool(res.isError)
                            except Exception as e:  # server/protocol error
                                text, is_err = "Error: %r" % e, True
                        c["secs"] = round(time.time() - t2, 1)
                        c["is_error"] = is_err
                        c["status"], c["detail"] = status_of(text)
                        c["result"] = short(text, 300)
                        c["result_chars"] = len(text)
                        turn["calls"].append(c)
                        text = compact(text)
                        if len(text) > MAX_RESULT:
                            text = text[:MAX_RESULT] + " ...[truncated]"
                        msgs.append(
                            {
                                "role": "tool",
                                "tool_call_id": tc.id,
                                "content": text,
                            }
                        )
                        await asyncio.sleep(a.pace)
    except Exception as e:
        err = repr(e)[:600]
    return dict(
        task_id=task["id"],
        rep=rep,
        model=a.model,
        temperature=a.temperature,
        interface="mcp",
        elapsed_s=round(time.time() - t0, 1),
        n_turns=len(turns),
        hit_max_turns=final is None and err is None,
        final=final,
        harness_error=err,
        turns=turns,
        ts=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )


async def server_tools(key):
    hdr = {"Authorization": "Bearer " + key}
    async with streamablehttp_client(MCP_URL, headers=hdr) as (r, w, _):
        async with ClientSession(r, w) as s:
            init = await s.initialize()
            tl = await s.list_tools()
    tools = [
        {
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description or "",
                "parameters": t.inputSchema,
            },
        }
        for t in tl.tools
    ]
    return tools, init.instructions or ""


async def main_async(a):
    key = api_key()
    tasks = [
        t
        for t in json.load(open(os.path.join(HERE, "tasks.json")))
        if t["id"] in MCP_TASKS and (not a.only or t["id"] in a.only)
    ]
    tools, instr = await server_tools(key)
    if not a.server_instructions:
        instr = ""
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    done = set()
    if os.path.exists(a.out):
        for line in open(a.out):
            r = json.loads(line)
            if not r.get("harness_error"):
                done.add((r["task_id"], r["rep"]))
    meta = dict(
        interface="mcp",
        mcp_url=MCP_URL,
        llm_base=a.llm_base,
        model=a.model,
        temperature=a.temperature,
        max_turns=a.max_turns,
        max_result_chars=MAX_RESULT,
        server_instructions=bool(instr),
        n_tools=len(tools),
        tools=[t["function"]["name"] for t in tools],
        started=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )
    json.dump(meta, open(a.out.replace(".jsonl", ".meta.json"), "w"), indent=1)
    jobs = [
        (t, r)
        for r in range(a.reps)
        for t in tasks
        if (t["id"], r) not in done
    ]
    print("%d runs to do" % len(jobs), flush=True)
    sem = asyncio.Semaphore(a.workers)
    lock = asyncio.Lock()
    n = [0]

    async def go(t, r):
        async with sem:
            rec = await run_one(t, r, a, key, tools, instr)
        async with lock:
            with open(a.out, "a") as f:
                f.write(json.dumps(rec) + "\n")
            n[0] += 1
            calls = [
                c["tool"] + ":" + (c["app"] or "-")
                for tu in rec["turns"]
                for c in tu["calls"]
            ]
            print(
                "[%d/%d] %s r%d %.0fs %s %s"
                % (
                    n[0],
                    len(jobs),
                    t["id"],
                    r,
                    rec["elapsed_s"],
                    calls,
                    rec["harness_error"] or "",
                ),
                flush=True,
            )

    await asyncio.gather(*(go(t, r) for t, r in jobs))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="rtx.qwen4-35b-a3b")
    ap.add_argument("--temperature", type=float, default=0.1)
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--max-turns", type=int, default=15)
    ap.add_argument("--pace", type=float, default=0.3)
    ap.add_argument(
        "--llm-base",
        default=LLM_BASE,
        help="OpenAI-compatible LLM endpoint; tools stay on atomgpt.org/mcp",
    )
    ap.add_argument("--only", nargs="*")
    ap.add_argument(
        "--server-instructions",
        action="store_true",
        help="append the MCP server's instructions to the system prompt",
    )
    ap.add_argument(
        "--out",
        default=os.path.join(HERE, "results", "mcp_qwen4", "runs.jsonl"),
    )
    asyncio.run(main_async(ap.parse_args()))


if __name__ == "__main__":
    main()
