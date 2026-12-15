# AGAPI tool-selection benchmark: runs

Setup: model=openai/gpt-oss-20b, temperature=0.1, dispatch=full, max_iterations=15, agapi_git=661a6de, api_base=https://atomgpt.org

- Tasks: 42, runs: 126 (excluded 0 runs lost to platform outages)
- Tool-selection accuracy (acceptable path satisfied): 99/126 (79%), 95% CI 71-85%
- Tool-selection accuracy excluding runs aborted by an invalid call (selection not completed): 99/106 (93%)
- Runs that called a tool outside every acceptable path (wrong or hallucinated tool): 3/126 (2%); hallucinated tool names: 2
- First tool acceptable: 123/126 (98%)
- Strict (no extraneous tools): 77/126 (61%)
- Calls syntactically valid (JSON, name, schema): 392/474 (83%)
  - bad JSON 24, malformed name 27, schema-invalid 57
- Calls with valid arguments (syntax + structure + accepted by tool): 348/474 (73%); malformed POSCAR arguments: 30
- Semantic argument checks passed (runs with checkable calls): 64/64 (100%)
- Executed calls returning an error: 170/450 (38%); by cause: arg 78, tool 61, rate 23, no_data 8
- Required steps all executed without error: 84/126 (67%)
- End-to-end success (all criteria): 81/126 (64%)
- Runs with >=1 tool call: 122

## Outcomes

- success: 81
- invalid_call_aborted_run: 20
- required_step_failed_bad_argument: 10
- required_step_failed_tool_error: 5
- stopped_to_ask: 5
- execution_error_aborted_run: 3
- answered_without_tools: 1
- iteration_limit: 1

## By category

| Category | Runs | Selection | First tool | Args (semantic) | Success |
|---|---|---|---|---|---|
| Apply | 3 | 3/3 (100%) | 1/3 (33%) | 3/3 (100%) | 0/3 (0%) |
| Build | 12 | 11/12 (92%) | 12/12 (100%) | 11/11 (100%) | 11/12 (92%) |
| Characterize | 15 | 15/15 (100%) | 15/15 (100%) | 5/5 (100%) | 14/15 (93%) |
| Explore | 51 | 34/51 (67%) | 50/51 (98%) | 29/29 (100%) | 32/51 (63%) |
| Off-topic | 3 | 3/3 (100%) | 3/3 (100%) | n/a | 3/3 (100%) |
| Predict | 24 | 23/24 (96%) | 24/24 (100%) | 3/3 (100%) | 13/24 (54%) |
| Validate | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) |
| Workflow | 15 | 7/15 (47%) | 15/15 (100%) | 10/10 (100%) | 5/15 (33%) |

## Per task

| Task | Sel | Outcomes | Tools (rep 0) |
|---|---|---|---|
| A01 | 3/3 | required_step_failed_bad_argument:2, required_step_failed_tool_error:1 | esmfold > protein_fold |
| B01 | 3/3 | success:3 | query_by_jid > make_supercell |
| B02 | 2/3 | success:2, stopped_to_ask:1 | query_by_formula > query_by_jid > make_supercell > make_supercell > create_vacancy > alignn_ff_relax > alignn_ff_optimize > alignn_ff_single_point > alignn_predict |
| B03 | 3/3 | success:3 | query_by_formula > query_by_formula > query_by_formula > query_by_formula > query_by_jid > query_by_jid > query_by_jid > query_by_jid > generate_interface |
| B04 | 3/3 | success:3 | find_extreme > query_by_formula > query_by_jid > substitute_atom > alignn_predict |
| C01 | 3/3 | success:3 | query_by_jid > generate_xrd_pattern |
| C02 | 3/3 | success:3 | query_by_formula > query_by_jid > slakonet_bandstructure |
| C03 | 3/3 | success:2, execution_error_aborted_run:1 | diffractgpt_predict > diffractgpt_predict > generate_xrd_pattern > pxrd_match |
| C04 | 3/3 | success:3 | pxrd_match |
| C05 | 3/3 | success:3 | query_by_formula > query_by_jid > generate_xrd_pattern |
| E01 | 3/3 | success:3 | query_by_formula |
| E02 | 3/3 | success:3 | query_by_jid |
| E03 | 1/3 | invalid_call_aborted_run:2, success:1 | list_jarvis_columns |
| E04 | 3/3 | success:3 | query_by_formula > alignn_predict |
| E05 | 1/3 | invalid_call_aborted_run:2, success:1 | list_jarvis_columns |
| E06 | 3/3 | success:3 | find_extreme |
| E07 | 1/3 | invalid_call_aborted_run:2, success:1 | list_jarvis_columns |
| E08 | 1/3 | success:1, invalid_call_aborted_run:2 | query_by_property |
| E09 | 2/3 | success:2, invalid_call_aborted_run:1 | find_extreme |
| E10 | 1/3 | invalid_call_aborted_run:2, success:1 | list_jarvis_columns |
| E11 | 0/3 | invalid_call_aborted_run:3 | list_jarvis_columns |
| E12 | 3/3 | success:3 | query_by_formula > query_by_jid |
| E13 | 1/3 | success:1, invalid_call_aborted_run:2 | query_by_property |
| E14 | 3/3 | success:3 | query_by_jid |
| E15 | 3/3 | success:3 | query_mp > query_by_formula > query_by_jid > query_mp |
| E16 | 2/3 | answered_without_tools:1, success:2 | - |
| E17 | 3/3 | success:3 | search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_crossref |
| E18 | 3/3 | execution_error_aborted_run:2, success:1 | query_by_formula > query_by_jid > list_jarvis_columns > query_by_property > query_by_jid > query_by_jid > query_by_jid > query_by_property |
| N01 | 3/3 | success:3 | - |
| P01 | 3/3 | success:3 | alignn_predict > alignn_predict |
| P02 | 3/3 | success:3 | alignn_predict |
| P03 | 3/3 | required_step_failed_bad_argument:3 | alignn_ff_optimize > alignn_ff_single_point > alignn_ff_optimize > alignn_ff_optimize > alignn_ff_optimize > alignn_ff_optimize |
| P04 | 3/3 | required_step_failed_bad_argument:3 | alignn_ff_single_point |
| P05 | 3/3 | required_step_failed_tool_error:3 | query_by_jid > alignn_ff_md > alignn_ff_md > alignn_ff_single_point > make_supercell > alignn_ff_md > alignn_ff_md > alignn_ff_md > alignn_ff_md > alignn_ff_md |
| P06 | 3/3 | required_step_failed_bad_argument:1, success:2 | alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict |
| P07 | 3/3 | success:3 | query_by_formula > battery_predict |
| P08 | 2/3 | success:2, invalid_call_aborted_run:1 | query_by_formula > alignn_predict |
| W01 | 0/3 | iteration_limit:1, stopped_to_ask:2 | query_by_elements > query_by_jid > make_supercell > substitute_atom > generate_xrd_pattern > alignn_ff_optimize > alignn_ff_single_point > alignn_ff_optimize > alignn_ff_optimize > alignn_ff_optimize > alignn_ff_optimize > alignn_ff_optimize > alignn_ff_optimize > alignn_ff_optimize > alignn_ff_optimize |
| W02 | 2/3 | required_step_failed_bad_argument:1, stopped_to_ask:1, required_step_failed_tool_error:1 | find_extreme > query_by_formula > query_by_jid > make_supercell > create_vacancy > create_vacancy > alignn_ff_optimize > alignn_ff_single_point > alignn_predict > slakonet_bandstructure |
| W03 | 0/3 | stopped_to_ask:1, invalid_call_aborted_run:2 | list_jarvis_columns > list_jarvis_columns > query_by_property > query_by_property > query_by_property > query_by_property > query_by_property > query_by_property > query_by_property > query_by_jid |
| W04 | 3/3 | success:3 | query_by_jid > make_supercell > create_vacancy > alignn_predict > alignn_predict > alignn_ff_relax |
| W05 | 2/3 | invalid_call_aborted_run:1, success:2 | list_jarvis_columns |

## Execution errors

- 44 x alignn_ff_optimize: ALIGNN-FF optimize error: Client error '# Unprocessable Entity' for ur
- 21 x alignn_ff_md: ALIGNN-FF MD error: Client error '# Unprocessable Entity' for url 'https://a
- 21 x alignn_predict: HTTP #: {"detail":"Error: could not convert string to float: '#.#\"'"}
- 20 x list_jarvis_columns: EXCEPTION TypeError: list_jarvis_columns() got an unexpected keyword 
- 8 x alignn_ff_relax: ALIGNN-FF failed: #
- 8 x query_by_jid: API error (#): {"detail":"Please wait #.#s between queries."}
- 8 x alignn_ff_single_point: ALIGNN-FF single point error: API error (#): {"detail":"Error: cou
- 7 x query_by_formula: API error (#): {"detail":"Please wait #.#s between queries."}
- 5 x find_extreme: No materials with formation_energy_per_atom data
- 4 x alignn_predict: HTTP #: {"detail":"Please wait #.#s between queries."}
- 3 x protein_fold: Protein folding failed: #
- 3 x query_by_jid: Material JVASP-# not found
- 2 x esmfold: Unknown function: 'esmfold'
- 2 x diffractgpt_predict: 'str' object has no attribute 'get'
- 2 x query_oqmd: OQMD query error: API error (#): {"detail":"Something went wrong on the server
