#!/bin/bash
# Qwen4 then DeepSeek, all 42 tasks x 3, with agapi df03576 (md, protein_fold,
# diffractgpt client fixes) and the DiffractGPT prompt fix on the server.
cd "$(dirname "$0")/../.."
P=~/miniforge3/envs/slako312/bin/python
D=results/rerun_df03576
$P run_toolsel_bench.py --model qwen4-35b-a3b --llm-base http://localhost:8910/v1 \
  --reps 3 --workers 1 --out $D/qwen4/runs.jsonl > $D/qwen4.run.log 2>&1
$P run_toolsel_bench.py --model DeepSeek-V4.1-Flash-1214 --llm-base http://<dgx-spark>:8888/v1 \
  --reps 3 --workers 1 --out $D/deepseek/runs.jsonl > $D/deepseek.run.log 2>&1
echo DONE > $D/DONE
