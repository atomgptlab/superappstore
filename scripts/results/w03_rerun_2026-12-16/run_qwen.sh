#!/bin/bash
cd "$(dirname "$0")/../.."
S=results/w03_rerun_2026-12-16; P=~/miniforge3/envs/slako312/bin/python
until curl -s -m 3 localhost:8910/v1/models | grep -q '"id"'; do sleep 10; done
$P run_toolsel_bench.py --model qwen4-35b-a3b --llm-base http://localhost:8910/v1 --only W03 --reps 3 --workers 1 --out $S/qwen4.jsonl > $S/qwen4.log 2>&1
for m in gptoss qwen4; do $P score_toolsel_bench.py $S/$m.jsonl > /dev/null 2>&1; done
echo DONE > $S/DONE
