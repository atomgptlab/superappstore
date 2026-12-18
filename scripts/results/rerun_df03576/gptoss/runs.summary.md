# AGAPI tool-selection benchmark: runs

Setup: model=openai/gpt-oss-20b, temperature=0.1, dispatch=full, max_iterations=15, agapi_git=df03576, api_base=https://atomgpt.org

- Tasks: 42, runs: 126 (excluded 0 runs lost to platform outages)
- Tool-selection accuracy (acceptable path satisfied): 97/126 (77%), 95% CI 69-83%
- Tool-selection accuracy excluding runs aborted by an invalid call (selection not completed): 97/106 (92%)
- Runs that called a tool outside every acceptable path (wrong or hallucinated tool): 0/126 (0%); hallucinated tool names: 0
- First tool acceptable: 124/126 (98%)
- Strict (no extraneous tools): 84/126 (67%)
- Calls syntactically valid (JSON, name, schema): 328/397 (83%)
  - bad JSON 28, malformed name 15, schema-invalid 54
- Calls with valid arguments (syntax + structure + accepted by tool): 294/397 (74%); malformed POSCAR arguments: 18
- Semantic argument checks passed (runs with checkable calls): 65/65 (100%)
- Executed calls returning an error: 79/369 (21%); by cause: arg 56, tool 11, rate 6, no_data 6
- Required steps all executed without error: 90/126 (71%)
- End-to-end success (all criteria): 88/126 (70%)
- Runs with >=1 tool call: 121

## Outcomes

- success: 88
- invalid_call_aborted_run: 20
- stopped_to_ask: 5
- required_step_failed_bad_argument: 4
- required_step_failed_tool_error: 3
- execution_error_aborted_run: 2
- incomplete_sequence: 2
- asked_clarification: 1
- answered_without_tools: 1

## By category

| Category | Runs | Selection | First tool | Args (semantic) | Success |
|---|---|---|---|---|---|
| Apply | 3 | 2/3 (67%) | 2/3 (67%) | 2/2 (100%) | 0/3 (0%) |
| Build | 12 | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) | 10/12 (83%) |
| Characterize | 15 | 15/15 (100%) | 15/15 (100%) | 6/6 (100%) | 14/15 (93%) |
| Explore | 51 | 33/51 (65%) | 50/51 (98%) | 28/28 (100%) | 33/51 (65%) |
| Off-topic | 3 | 3/3 (100%) | 3/3 (100%) | n/a | 3/3 (100%) |
| Predict | 24 | 22/24 (92%) | 24/24 (100%) | 3/3 (100%) | 18/24 (75%) |
| Validate | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) |
| Workflow | 15 | 7/15 (47%) | 15/15 (100%) | 11/11 (100%) | 7/15 (47%) |

## Per task

| Task | Sel | Outcomes | Tools (rep 0) |
|---|---|---|---|
| A01 | 2/3 | required_step_failed_tool_error:2, asked_clarification:1 | protein_fold |
| B01 | 3/3 | success:3 | query_by_jid > make_supercell > make_supercell |
| B02 | 3/3 | success:2, required_step_failed_tool_error:1 | query_by_formula > query_by_jid > make_supercell > create_vacancy > alignn_ff_relax > alignn_predict |
| B03 | 3/3 | execution_error_aborted_run:1, success:2 | query_by_formula > query_by_formula > query_by_jid > query_by_jid > generate_interface > alignn_ff_optimize > alignn_ff_optimize > alignn_predict > alignn_predict |
| B04 | 3/3 | success:3 | query_by_formula > query_by_jid > substitute_atom > alignn_ff_optimize > alignn_predict |
| C01 | 3/3 | success:3 | query_by_jid > generate_xrd_pattern |
| C02 | 3/3 | success:3 | query_by_formula > query_by_jid > slakonet_bandstructure |
| C03 | 3/3 | success:2, execution_error_aborted_run:1 | diffractgpt_predict > query_by_formula |
| C04 | 3/3 | success:3 | pxrd_match |
| C05 | 3/3 | success:3 | query_by_formula > query_by_jid > generate_xrd_pattern |
| E01 | 3/3 | success:3 | query_by_formula |
| E02 | 3/3 | success:3 | query_by_jid |
| E03 | 0/3 | invalid_call_aborted_run:3 | list_jarvis_columns |
| E04 | 3/3 | success:3 | query_by_formula > query_by_property |
| E05 | 1/3 | invalid_call_aborted_run:2, success:1 | list_jarvis_columns |
| E06 | 3/3 | success:3 | find_extreme |
| E07 | 3/3 | success:3 | query_by_formula > query_by_formula > query_by_formula |
| E08 | 1/3 | invalid_call_aborted_run:2, success:1 | list_jarvis_columns |
| E09 | 1/3 | invalid_call_aborted_run:2, success:1 | list_jarvis_columns |
| E10 | 1/3 | invalid_call_aborted_run:2, success:1 | list_jarvis_columns |
| E11 | 1/3 | success:1, invalid_call_aborted_run:2 | find_extreme > query_by_formula |
| E12 | 3/3 | success:3 | find_extreme > query_by_formula > query_by_formula > query_by_jid |
| E13 | 0/3 | invalid_call_aborted_run:3 | list_jarvis_columns |
| E14 | 3/3 | success:3 | query_by_jid |
| E15 | 3/3 | success:3 | query_mp > query_by_formula > query_mp > query_by_jid |
| E16 | 2/3 | answered_without_tools:1, success:2 | - |
| E17 | 3/3 | success:3 | search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_arxiv |
| E18 | 2/3 | success:2, invalid_call_aborted_run:1 | query_by_formula > query_by_jid > list_jarvis_columns > query_by_jid |
| N01 | 3/3 | success:3 | - |
| P01 | 3/3 | success:3 | alignn_predict |
| P02 | 3/3 | success:3 | alignn_predict |
| P03 | 3/3 | success:3 | alignn_ff_optimize > alignn_ff_optimize |
| P04 | 3/3 | required_step_failed_bad_argument:3 | alignn_ff_single_point |
| P05 | 3/3 | success:3 | query_by_jid > alignn_ff_md |
| P06 | 3/3 | required_step_failed_bad_argument:1, success:2 | alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict |
| P07 | 3/3 | success:3 | query_by_formula > battery_predict |
| P08 | 1/3 | success:1, invalid_call_aborted_run:2 | query_by_formula > list_jarvis_columns > query_by_property |
| W01 | 1/3 | incomplete_sequence:1, success:1, stopped_to_ask:1 | query_by_elements > query_by_jid > make_supercell > make_supercell > substitute_atom > generate_xrd_pattern > alignn_ff_optimize > alignn_predict |
| W02 | 2/3 | success:2, incomplete_sequence:1 | query_by_elements > query_by_jid > make_supercell > create_vacancy > alignn_ff_optimize > alignn_predict > slakonet_bandstructure |
| W03 | 0/3 | stopped_to_ask:2, invalid_call_aborted_run:1 | list_jarvis_columns > query_by_property > query_by_property > query_by_property > query_by_property > query_by_property > query_by_property > query_by_elements > query_by_jid > alignn_ff_optimize |
| W04 | 1/3 | stopped_to_ask:2, success:1 | query_by_jid > make_supercell > make_supercell > make_supercell > make_supercell > make_supercell > make_supercell > make_supercell > make_supercell > make_supercell |
| W05 | 3/3 | success:3 | query_by_formula |

## Execution errors

- 20 x list_jarvis_columns: EXCEPTION TypeError: list_jarvis_columns() got an unexpected keyword 
- 14 x alignn_ff_single_point: ALIGNN-FF single point error: API error (#): {"detail":"Error: cou
- 13 x alignn_predict: HTTP #: {"detail":"Error: could not convert string to float: '#.#\"'"}
- 6 x xrd_match: 'str' object has no attribute 'get'
- 4 x alignn_ff_optimize: ALIGNN-FF optimize error: Client error '# Bad Request' for url 'https:
- 3 x protein_fold: Protein folding failed: #
- 3 x query_by_formula: API error (#): {"detail":"Please wait #.#s between queries."}
- 3 x find_extreme: No materials with formation_energy_per_atom data
- 3 x query_by_jid: Material JVASP-# not found
- 1 x alignn_ff_optimize: {'type': 'error', 'detail': 'Computation exceeded the #s limit. Try sm
- 1 x alignn_predict: HTTP #: {"detail":"Error: could not convert string to float: '-#...\"'"}
- 1 x alignn_predict: EXCEPTION TypeError: alignn_predict() got an unexpected keyword argument '
- 1 x xrd_match: EXCEPTION TypeError: xrd_match() got an unexpected keyword argument 'query'
- 1 x query_oqmd: OQMD query error: API error (#): {"detail":"Something went wrong on the server
- 1 x search_arxiv: ArXiv search error: API error (#): {"detail":"Please wait #.#s between queri
