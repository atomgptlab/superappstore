#!/bin/bash
# Haiku 5.5 re-run with agapi df03576, started once the DeepSeek re-run of the
# same batch has finished (it writes the DONE marker).
cd "$(dirname "$0")/../.."
D=results/rerun_df03576
while [ ! -f "$D/DONE" ]; do sleep 60; done
~/miniforge3/envs/slako312/bin/python run_toolsel_bench.py \
  --model claude-haiku-5-5 --no-temperature \
  --llm-base https://api.anthropic.com/v1/ \
  --llm-key-file ~/.config/anthropic/key \
  --reps 3 --workers 1 \
  --out $D/haiku/runs.jsonl \
  > $D/haiku.run.log 2>&1
echo DONE > $D/HAIKU_DONE
