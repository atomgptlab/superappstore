# AGAPI tool-selection benchmark: qwen4

Setup: model=qwen4-35b-a3b, temperature=0.1, dispatch=full, max_iterations=15, agapi_git=806fcfb, api_base=https://atomgpt.org

- Tasks: 1, runs: 3 (excluded 0 runs lost to platform outages)
- Tool-selection accuracy (acceptable path satisfied): 3/3 (100%), 95% CI 44-100%
- Tool-selection accuracy excluding runs aborted by an invalid call (selection not completed): 3/3 (100%)
- Runs that called a tool outside every acceptable path (wrong or hallucinated tool): 0/3 (0%); hallucinated tool names: 0
- First tool acceptable: 3/3 (100%)
- Strict (no extraneous tools): 3/3 (100%)
- Calls syntactically valid (JSON, name, schema): 22/22 (100%)
  - bad JSON 0, malformed name 0, schema-invalid 0
- Calls with valid arguments (syntax + structure + accepted by tool): 22/22 (100%); malformed POSCAR arguments: 0
- Semantic argument checks passed (runs with checkable calls): n/a
- Executed calls returning an error: 3/22 (14%); by cause: rate 3
- Required steps all executed without error: 3/3 (100%)
- End-to-end success (all criteria): 3/3 (100%)
- Runs with >=1 tool call: 3

## Outcomes

- success: 3

## By category

| Category | Runs | Selection | First tool | Args (semantic) | Success |
|---|---|---|---|---|---|
| Workflow | 3 | 3/3 (100%) | 3/3 (100%) | n/a | 3/3 (100%) |

## Per task

| Task | Sel | Outcomes | Tools (rep 0) |
|---|---|---|---|
| W03 | 3/3 | success:3 | query_by_property > query_by_formula > query_by_formula > query_by_jid > alignn_ff_optimize > slakonet_bandstructure > generate_xrd_pattern |

## Execution errors

- 3 x query_by_formula: API error (#): {"detail":"Please wait #.#s between queries."}
