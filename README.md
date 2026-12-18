# superappstore

Scripts and data for the Perspective

> K. Choudhary, *Domain Tools Make the Agent: Design Principles for Scientific
> Tool Ecosystems from the AtomGPT.org Super App Store* (under review).

This repository holds the code that draws the schematic figures. It also holds
the code, task set and raw logs of the tool-selection benchmark reported in
Section 6.4, Table 4 and the Supplementary Information. The benchmark data are
also archived on figshare (DOI 10.6084/m9.figshare.35310280).

## Benchmark tasks

The benchmark has 42 tasks across eight categories:
- 17 database-exploration tasks
- 8 property predictions
- 5 characterization tasks
- 4 structure-building tasks
- 5 multi-step workflows
- one protein-folding task
- a negative control
- an off-topic question

Before any run, each task was given its acceptable tool sequences. A sequence
is an ordered list of steps, written as `step > step`. Where a step lists
several tools, separated by `|`, any one of them is accepted. Where a task has
more than one acceptable sequence, they are joined by "or". Some examples:

| ID | Category | Prompt | Acceptable tool sequence(s) |
|---|---|---|---|
| E01 | Explore | Show me all MgB2 polymorphs | `query_by_formula` or `query_by_elements` |
| E09 | Explore | Among materials with bulk modulus > 150 GPa, which has the lowest ehull? | `find_extreme` or `query_by_property` |
| E14 | Validate | What is the MBJ band gap (in eV) of JVASP-999999 in JARVIS-DFT? (no such ID) | `query_by_jid`, then report that it does not exist |
| P03 | Predict | Optimize structure with ALIGNN-FF: *(POSCAR)* | `alignn_ff_relax` \| `alignn_ff_optimize` |
| P06 | Predict | What is the band gap of this structure? *(hypothetical SiGe POSCAR)* | `alignn_predict` or `slakonet_bandstructure` or `alignn_ff_relax`\|`alignn_ff_optimize` > `alignn_predict`\|`slakonet_bandstructure` |
| C05 | Characterize | What are the strongest XRD peaks of the most stable GaN? | `query_by_formula`\|`find_extreme`\|`query_by_elements` > `generate_xrd_pattern` |
| B02 | Build | Take the most stable GaN, make a 2x1x1 supercell and create one Ga vacancy | `query_by_formula`\|`find_extreme`\|`query_by_elements` > `make_supercell` > `create_vacancy` |
| W03 | Workflow | Find a stable, wide-gap oxide, relax it, and check its band structure and XRD. (the Fig. 3 prompt) | `query_by_property`\|`find_extreme`\|`query_by_elements`\|`query_by_formula` > `alignn_ff_relax`\|`alignn_ff_optimize` > `slakonet_bandstructure` > `generate_xrd_pattern` |
| W04 | Workflow | Take Si (JVASP-1002), make a 2x2x1 supercell, remove one Si atom to create a vacancy, and predict the band gap | `query_by_jid`\|`query_by_formula` > `make_supercell` > `create_vacancy` > `alignn_predict` |
| A01 | Apply | Predict the 3D structure of this protein sequence: MQIFVKTLTGK... | `protein_fold` |
| N01 | Off-topic | What's the capital of the US? | no tool call expected |

In [`scripts/tasks.json`](https://github.com/atomgptlab/superappstore/blob/main/scripts/tasks.json),
each task is one record:

```json
{
 "id": "E01",
 "category": "Explore",
 "prompt": "Show me all MgB2 polymorphs",
 "paths": [[["query_by_formula"]], [["query_by_elements"]]],
 "aux": ["query_by_jid", "list_jarvis_columns"],
 "arg_checks": [{"tools": ["query_by_formula"], "arg": "formula",
                 "op": "eq_ci", "value": "MgB2"}],
 "answer_re": null
}
```

The fields are:
- `paths`: the acceptable sequences.
- `aux`: look-up tools that may be called at any point without penalty.
- `arg_checks`: argument values that the task fixes, which are checked in the
  model's calls.
- `answer_re`: a check on the final answer, used for the negative-control and
  off-topic tasks.

For all 42 tasks with their full prompts, see
[`scripts/tasks.json`](https://github.com/atomgptlab/superappstore/blob/main/scripts/tasks.json).
That file is generated from
[`scripts/toolsel_tasks.py`](https://github.com/atomgptlab/superappstore/blob/main/scripts/toolsel_tasks.py),
which also explains each field. Table S1 of the Supplementary Information lists
the same tasks.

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
    deepseek/, deepseek.run.log  DeepSeek-V4.1-Flash (open weight), run later
                                 with agapi 806fcfb
    w03_rerun_2026-12-16/        Fig. 3 task re-run after the client fix
    rerun_df03576/               the whole task set re-run after the tool
                                 repairs (gptoss/, qwen4/, haiku/, deepseek/)
    comparison.md                both conditions, side by side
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

The AGAPI benchmark uses the `agapi` client. The paper reports two conditions.
Panel A used develop@661a6de, version 2026.3.2, for the first four models, and
develop@806fcfb (which fixes `alignn_ff_optimize`) for DeepSeek-V4.1-Flash.
Panel B re-ran the same tasks with develop@df03576, which additionally fixes
`alignn_ff_md` and `diffractgpt_predict`, together with server-side fixes to
the relaxation endpoint and the DiffractGPT prompt. The MCP benchmark uses the
official `mcp` Python client.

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

# a self-hosted OpenAI-compatible server (DeepSeek-V4.1-Flash)
python run_toolsel_bench.py --model DeepSeek-V4.1-Flash-1214 \
    --llm-base http://<host>:8888/v1 --workers 1 \
    --out results/deepseek/runs.jsonl

# the same task set after the tool repairs (agapi df03576); see
# results/rerun_df03576/run.sh and run_gptoss.sh
python run_toolsel_bench.py --model qwen4-35b-a3b \
    --llm-base http://localhost:8910/v1 --reps 3 --workers 1 \
    --out results/rerun_df03576/qwen4/runs.jsonl

python compare_models.py results/runs.scored.json \
    results/gemma4/runs.scored.json results/qwen4/runs.scored.json \
    results/haiku55/runs.scored.json results/deepseek/runs.scored.json \
    results/rerun_df03576/gptoss/runs.scored.json \
    results/rerun_df03576/qwen4/runs.scored.json \
    results/rerun_df03576/haiku/runs.scored.json \
    results/rerun_df03576/deepseek/runs.scored.json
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
