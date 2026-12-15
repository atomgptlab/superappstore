# superappstore

Scripts and data for the Perspective

> K. Choudhary, *Domain Tools Make the Agent: Design Principles for Scientific
> Tool Ecosystems from the AtomGPT.org Super App Store*, Digital Discovery
> (under revision).

This repository holds the code that draws the schematic figures. It also holds
the code, task set and raw logs of the tool-selection benchmark reported in
Section 6.4, Table 4 and the Supplementary Information. The benchmark data are
also archived on figshare (DOI 10.6084/m9.figshare.35310280).

## Layout

```
make_figs.py                     Fig. 1 (architecture), Fig. 2 (discovery loop)
requirements.txt
scripts/
  toolsel_tasks.py, tasks.json   42 tasks: prompt, acceptable tool sequences,
                                 required arguments, answer checks
  run_toolsel_bench.py           runs the AGAPI agent, logs every tool call
  score_toolsel_bench.py         scores a run (selection, arguments, outcome)
  compare_models.py              builds results/comparison.md
  make_si.py                     writes ../SI.tex from the scored runs
  mcp_tasks.py                   13-task subset for the MCP interface
  run_mcp_bench.py               same tasks through atomgpt.org/mcp
  score_mcp_bench.py             scores an MCP run
  results/
    runs.*, run*.log             gpt-oss-20b (open weight)
    gemma4/, qwen4/              open-weight models
    haiku55/                     Claude Haiku 5.5 (commercial)
    comparison.md                four-model summary
    mcp_qwen4/                   MCP subset with Qwen4 (not in the paper)
    mcp_qwen4_viasite/           partial MCP run, LLM routed through the site
```

Each `runs.jsonl` holds one record per run. A record contains:
- every LLM turn;
- the raw tool calls, with the name and argument string exactly as emitted;
- the parsed arguments;
- the tool result and timing.

The other files in each results folder:
- `runs.scored.json` adds the per-run scores.
- `runs.summary.md` gives the aggregate numbers.
- `runs.meta.json` records the model, temperature, and AGAPI version and commit.

## Requirements

```
pip install -r requirements.txt
```

The AGAPI benchmark uses the `agapi` client. The paper used develop@661a6de,
version 2026.3.2. The MCP benchmark uses the official `mcp` Python client.

## Credentials

No keys are stored in this repository. The runners read them at run time:

- AtomGPT.org: `$AGAPI_KEY` or `~/.config/agapi/key`. You need a free account
  at https://atomgpt.org.
- Other OpenAI-compatible LLM endpoints: pass `--llm-base URL` and
  `--llm-key-file PATH`.

## Reproduce

```
cd scripts

# AGAPI benchmark: 42 tasks x 3 repetitions (default model gpt-oss-20b)
python run_toolsel_bench.py --reps 3 --workers 3 --out results/runs.jsonl
python score_toolsel_bench.py results/runs.jsonl

# another model served on atomgpt.org
python run_toolsel_bench.py --model rtx.qwen4-35b-a3b \
    --out results/qwen4/runs.jsonl

# a commercial model through an OpenAI-compatible endpoint
python run_toolsel_bench.py --model claude-haiku-5-5 --no-temperature \
    --llm-base https://api.anthropic.com/v1/ \
    --llm-key-file ~/.config/anthropic/key \
    --out results/haiku55/runs.jsonl

python compare_models.py         # writes results/comparison.md
python make_si.py                # writes ../SI.tex

# MCP subset
python run_mcp_bench.py --server-instructions \
    --out results/mcp_qwen4/runs.jsonl
python score_mcp_bench.py results/mcp_qwen4/runs.jsonl

# figures
cd .. && python make_figs.py
```

Runs can be resumed: running again with the same `--out` skips the runs that
have already finished. Results depend on the live state of the AtomGPT.org
endpoints, so repeated runs will not exactly match the archived logs.

## Notes

- The MCP subset (13 tasks, Qwen4) is kept for reference and is not discussed
  in the paper. Several of its failures came from server-side problems at the
  time of the run:
  - the force-field relaxation and ALIGNN endpoints timed out or returned
    output that could not be parsed;
  - the external ESMFold service was unavailable;
  - the proxy timed out on long calls.
- The AGAPI client keeps only the last 20 messages of context. This ended 3
  Claude Haiku 5.5 runs, which are scored as `client_context_error` (see the
  paper).

## License

See [LICENSE](LICENSE).
