| Metric | openai/gpt-oss-20b | gemma-4-26b | rtx.qwen4-35b-a3b | claude-haiku-5-5 | DeepSeek-V4.1-Flash-1214 |
|---|---|---|---|---|---|
| Tool-selection accuracy | 99/126 (79%) | 124/126 (98%) | 124/126 (98%) | 123/126 (98%) | 126/126 (100%) |
|   excl. runs aborted by an invalid call | 99/106 (93%) | 124/126 (98%) | 124/126 (98%) | 123/126 (98%) | 126/126 (100%) |
| Wrong/hallucinated tool (runs) | 3/126 (2%); hallucinated tool names: 2 | 0/126 (0%); hallucinated tool names: 4 | 2/126 (2%); hallucinated tool names: 0 | 1/126 (1%); hallucinated tool names: 0 | 0/126 (0%); hallucinated tool names: 0 |
| First tool acceptable | 123/126 (98%) | 117/126 (93%) | 124/126 (98%) | 126/126 (100%) | 126/126 (100%) |
| Strict (no extraneous tools) | 77/126 (61%) | 104/126 (83%) | 86/126 (68%) | 100/126 (79%) | 89/126 (71%) |
| Calls syntactically valid | 392/474 (83%) | 442/463 (95%) | 512/522 (98%) | 503/504 (100%) | 594/598 (99%) |
| Calls with valid arguments | 348/474 (73%); malformed POSCAR arguments: 30 | 401/463 (87%); malformed POSCAR arguments: 18 | 493/522 (94%); malformed POSCAR arguments: 0 | 495/504 (98%); malformed POSCAR arguments: 4 | 588/598 (98%); malformed POSCAR arguments: 0 |
| Semantic argument checks | 64/64 (100%) | 84/84 (100%) | 82/82 (100%) | 83/83 (100%) | 84/84 (100%) |
| Executed calls with errors | 170/450 (38%); by cause: arg 78, tool 61, rate 23, no_data 8 | 199/463 (43%); by cause: rate 109, tool 44, arg 41, no_data 5 | 182/522 (35%); by cause: tool 89, rate 70, arg 19, no_data 4 | 178/504 (35%); by cause: rate 104, tool 67, arg 4, no_data 3 | 103/598 (17%); by cause: rate 58, tool 35, arg 6, no_data 4 |
| Required steps all succeeded | 84/126 (67%) | 104/126 (83%) | 105/126 (83%) | 107/126 (85%) | 120/126 (95%) |
| End-to-end success | 81/126 (64%) | 104/126 (83%) | 105/126 (83%) | 106/126 (84%) | 120/126 (95%) |
