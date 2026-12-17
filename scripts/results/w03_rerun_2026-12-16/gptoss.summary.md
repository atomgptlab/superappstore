# AGAPI tool-selection benchmark: gptoss

Setup: model=openai/gpt-oss-20b, temperature=0.1, dispatch=full, max_iterations=15, agapi_git=806fcfb, api_base=https://atomgpt.org

- Tasks: 1, runs: 3 (excluded 0 runs lost to platform outages)
- Tool-selection accuracy (acceptable path satisfied): 0/3 (0%), 95% CI 0-56%
- Tool-selection accuracy excluding runs aborted by an invalid call (selection not completed): n/a
- Runs that called a tool outside every acceptable path (wrong or hallucinated tool): 0/3 (0%); hallucinated tool names: 0
- First tool acceptable: 3/3 (100%)
- Strict (no extraneous tools): 0/3 (0%)
- Calls syntactically valid (JSON, name, schema): 0/3 (0%)
  - bad JSON 0, malformed name 0, schema-invalid 3
- Calls with valid arguments (syntax + structure + accepted by tool): 0/3 (0%); malformed POSCAR arguments: 0
- Semantic argument checks passed (runs with checkable calls): n/a
- Executed calls returning an error: 3/3 (100%); by cause: arg 3
- Required steps all executed without error: 0/3 (0%)
- End-to-end success (all criteria): 0/3 (0%)
- Runs with >=1 tool call: 3

## Outcomes

- invalid_call_aborted_run: 3

## By category

| Category | Runs | Selection | First tool | Args (semantic) | Success |
|---|---|---|---|---|---|
| Workflow | 3 | 0/3 (0%) | 3/3 (100%) | n/a | 0/3 (0%) |

## Per task

| Task | Sel | Outcomes | Tools (rep 0) |
|---|---|---|---|
| W03 | 0/3 | invalid_call_aborted_run:3 | list_jarvis_columns |

## Execution errors

- 3 x list_jarvis_columns: EXCEPTION TypeError: list_jarvis_columns() got an unexpected keyword 
