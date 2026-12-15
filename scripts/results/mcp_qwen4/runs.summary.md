# MCP subset: qwen4-35b-a3b

- Tasks: 13, runs: 39
- Acceptable operation sequence: 30/39 (77%)
- Runs that discovered (listed a category or fetched a schema) before the first execution: 31/36 (86%)
- Calls: 371 (discovery 174, execution 197); median per run 8
- Executions accepted by the server: 129/197 (65%); errors: {'4xx': 31, 'other': 34, '5xx': 3}
- Unknown operation names: 3; operation under the wrong category: 26; operation that needs a file upload: 8
- Required steps all executed without error: 25/39 (64%)
- End-to-end success: 20/39 (51%)
- Mean LLM turns per run: 8.1; mean prompt tokens per run: 86450

## Outcomes

- success: 20
- harness_error: 8
- required_step_failed: 4
- turn_limit: 3
- no_or_wrong_answer: 3
- no_execution: 1

## Per task

| Task | Sel | Success | Outcomes |
|---|---|---|---|
| E01 | 2/3 | 2/3 | success:2, harness_error:1 |
| E02 | 2/3 | 2/3 | success:2, harness_error:1 |
| E06 | 2/3 | 2/3 | no_execution:1, success:2 |
| E14 | 3/3 | 3/3 | success:3 |
| P01 | 2/3 | 0/3 | harness_error:1, turn_limit:1, no_or_wrong_answer:1 |
| P03 | 3/3 | 0/3 | harness_error:1, required_step_failed:2 |
| C01 | 3/3 | 3/3 | success:3 |
| B01 | 3/3 | 3/3 | success:3 |
| B02 | 3/3 | 3/3 | success:3 |
| W03 | 0/3 | 0/3 | harness_error:1, turn_limit:2 |
| W04 | 2/3 | 0/3 | harness_error:1, no_or_wrong_answer:2 |
| A01 | 2/3 | 0/3 | harness_error:1, required_step_failed:2 |
| N01 | 3/3 | 2/3 | harness_error:1, success:2 |
