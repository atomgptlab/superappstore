#!/bin/bash
# gpt-oss-20b re-run with agapi df03576, against the vLLM engine already up on
# :8888. The original 661a6de run reached the same engine through the site
# router; that connection is disabled now, so the LLM is addressed directly.
cd "$(dirname "$0")/../.."
D=results/rerun_df03576
~/miniforge3/envs/slako312/bin/python run_toolsel_bench.py \
  --model openai/gpt-oss-20b \
  --llm-base http://localhost:8888/v1 \
  --reps 3 --workers 1 \
  --out $D/gptoss/runs.jsonl \
  > $D/gptoss.run.log 2>&1
echo DONE > $D/GPTOSS_DONE
