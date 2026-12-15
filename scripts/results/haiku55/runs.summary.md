# AGAPI tool-selection benchmark: runs

Setup: model=claude-haiku-5-5, temperature=None, dispatch=full, max_iterations=15, agapi_git=661a6de, api_base=https://atomgpt.org

- Tasks: 42, runs: 126 (excluded 0 runs lost to platform outages)
- Tool-selection accuracy (acceptable path satisfied): 123/126 (98%), 95% CI 93-99%
- Tool-selection accuracy excluding runs aborted by an invalid call (selection not completed): 123/126 (98%)
- Runs that called a tool outside every acceptable path (wrong or hallucinated tool): 1/126 (1%); hallucinated tool names: 0
- First tool acceptable: 126/126 (100%)
- Strict (no extraneous tools): 100/126 (79%)
- Calls syntactically valid (JSON, name, schema): 503/504 (100%)
  - bad JSON 0, malformed name 0, schema-invalid 1
- Calls with valid arguments (syntax + structure + accepted by tool): 495/504 (98%); malformed POSCAR arguments: 4
- Semantic argument checks passed (runs with checkable calls): 83/83 (100%)
- Executed calls returning an error: 178/504 (35%); by cause: rate 104, tool 67, arg 4, no_data 3
- Required steps all executed without error: 107/126 (85%)
- End-to-end success (all criteria): 106/126 (84%)
- Runs with >=1 tool call: 123

## Outcomes

- success: 106
- required_step_failed_tool_error: 16
- client_context_error: 3
- stopped_to_ask: 1

## By category

| Category | Runs | Selection | First tool | Args (semantic) | Success |
|---|---|---|---|---|---|
| Apply | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 0/3 (0%) |
| Build | 12 | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) |
| Characterize | 15 | 15/15 (100%) | 15/15 (100%) | 5/5 (100%) | 14/15 (93%) |
| Explore | 51 | 51/51 (100%) | 51/51 (100%) | 45/45 (100%) | 50/51 (98%) |
| Off-topic | 3 | 3/3 (100%) | 3/3 (100%) | n/a | 3/3 (100%) |
| Predict | 24 | 24/24 (100%) | 24/24 (100%) | 3/3 (100%) | 18/24 (75%) |
| Validate | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) |
| Workflow | 15 | 12/15 (80%) | 15/15 (100%) | 12/12 (100%) | 6/15 (40%) |

## Per task

| Task | Sel | Outcomes | Tools (rep 0) |
|---|---|---|---|
| A01 | 3/3 | required_step_failed_tool_error:3 | protein_fold |
| B01 | 3/3 | success:3 | query_by_jid > make_supercell |
| B02 | 3/3 | success:3 | query_by_formula > query_by_jid > make_supercell > create_vacancy |
| B03 | 3/3 | success:3 | query_by_formula > query_by_formula > query_by_formula > query_by_jid > query_by_jid > query_by_jid > query_by_jid > generate_interface |
| B04 | 3/3 | success:3 | query_by_formula > query_by_jid > make_supercell > substitute_atom > alignn_ff_optimize > alignn_ff_relax > alignn_predict > alignn_predict > alignn_predict |
| C01 | 3/3 | success:3 | query_by_jid > query_by_jid > generate_xrd_pattern |
| C02 | 3/3 | success:3 | query_by_formula > query_by_jid > slakonet_bandstructure |
| C03 | 3/3 | success:2, required_step_failed_tool_error:1 | pxrd_match > diffractgpt_predict |
| C04 | 3/3 | success:3 | pxrd_match |
| C05 | 3/3 | success:3 | query_by_formula > query_by_jid > generate_xrd_pattern |
| E01 | 3/3 | success:3 | query_by_formula > query_by_formula |
| E02 | 3/3 | success:3 | query_by_jid |
| E03 | 3/3 | success:3 | list_jarvis_columns > list_jarvis_columns > query_by_property > query_by_property > query_by_property > query_by_property > query_by_property |
| E04 | 3/3 | success:3 | query_by_formula > query_by_jid > list_jarvis_columns > find_extreme |
| E05 | 3/3 | success:3 | query_by_formula > list_jarvis_columns > list_jarvis_columns > query_by_jid > query_by_jid > find_extreme > find_extreme |
| E06 | 3/3 | success:3 | find_extreme |
| E07 | 3/3 | success:3 | query_by_formula > query_by_formula > query_by_formula > query_by_formula |
| E08 | 3/3 | success:3 | list_jarvis_columns > query_by_property > list_jarvis_columns > query_by_property |
| E09 | 3/3 | success:3 | list_jarvis_columns > find_extreme |
| E10 | 3/3 | success:3 | query_by_property |
| E11 | 3/3 | success:3 | query_by_formula > find_extreme > find_extreme > find_extreme |
| E12 | 3/3 | success:3 | query_by_formula > query_by_jid > query_by_jid |
| E13 | 3/3 | success:3 | query_by_property |
| E14 | 3/3 | success:3 | query_by_jid |
| E15 | 3/3 | success:3 | query_mp > query_by_formula |
| E16 | 3/3 | success:2, client_context_error:1 | search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_crossref |
| E17 | 3/3 | success:3 | search_crossref > search_crossref > search_arxiv > search_crossref > search_crossref > search_crossref > search_crossref |
| E18 | 3/3 | success:3 | query_by_formula > query_by_jid > list_jarvis_columns > find_extreme > find_extreme |
| N01 | 3/3 | success:3 | - |
| P01 | 3/3 | success:3 | alignn_predict > alignn_predict |
| P02 | 3/3 | success:3 | alignn_predict |
| P03 | 3/3 | required_step_failed_tool_error:3 | alignn_ff_optimize > alignn_ff_relax > alignn_ff_single_point |
| P04 | 3/3 | success:3 | alignn_ff_single_point |
| P05 | 3/3 | required_step_failed_tool_error:3 | query_by_jid > alignn_ff_md > alignn_ff_single_point > alignn_ff_md > make_supercell > alignn_ff_md |
| P06 | 3/3 | success:3 | alignn_predict > slakonet_bandstructure > alignn_predict |
| P07 | 3/3 | success:3 | query_by_formula > battery_predict |
| P08 | 3/3 | success:3 | query_by_formula > query_by_jid > query_by_jid > query_by_jid > query_by_jid > list_jarvis_columns > query_by_jid > query_by_jid > find_extreme |
| W01 | 3/3 | required_step_failed_tool_error:3 | query_by_formula > query_by_jid > query_by_jid > make_supercell > substitute_atom > generate_xrd_pattern > alignn_ff_optimize > alignn_ff_relax > alignn_ff_single_point > alignn_predict > slakonet_bandstructure |
| W02 | 2/3 | client_context_error:1, required_step_failed_tool_error:2 | query_by_formula > query_by_jid > query_mp > query_by_jid > make_supercell > create_vacancy > alignn_ff_optimize > alignn_ff_relax > alignn_ff_single_point > alignn_ff_optimize |
| W03 | 1/3 | client_context_error:1, stopped_to_ask:1, required_step_failed_tool_error:1 | list_jarvis_columns > find_extreme > query_by_jid > find_extreme > query_by_property > query_by_formula > query_by_jid > alignn_ff_optimize > alignn_ff_optimize > alignn_ff_relax |
| W04 | 3/3 | success:3 | query_by_jid > make_supercell > create_vacancy > alignn_predict > alignn_ff_optimize > alignn_ff_relax |
| W05 | 3/3 | success:3 | query_by_formula > query_by_formula > query_by_formula > query_by_jid > query_by_jid > query_by_jid > query_by_jid |

## Execution errors

- 31 x query_by_jid: API error (#): {"detail":"Please wait #.#s between queries."}
- 20 x alignn_ff_optimize: ALIGNN-FF optimize error: Client error '# Unprocessable Entity' for ur
- 17 x alignn_ff_relax: ALIGNN-FF failed: #
- 15 x query_by_formula: API error (#): {"detail":"Please wait #.#s between queries."}
- 13 x query_by_property: API error (#): {"detail":"Please wait #.#s between queries."}
- 11 x list_jarvis_columns: Column listing error: API error (#): {"detail":"Please wait #.#s betw
- 11 x alignn_ff_md: ALIGNN-FF MD error: Client error '# Unprocessable Entity' for url 'https://a
- 10 x search_arxiv: ArXiv search error: API error (#): {"detail":"Please wait #.#s between queri
- 8 x search_crossref: Crossref search error: API error (#): {"detail":"Please wait #.#s between
- 7 x find_extreme: API error (#): {"detail":"Please wait #.#s between queries."}
- 5 x alignn_predict: HTTP #: {"detail":"Please wait #.#s between queries."}
- 4 x find_extreme: No materials found
- 4 x alignn_predict: HTTP #: {"detail":"Error: could not convert string to float: '#.#\"'"}
- 3 x protein_fold: Protein folding failed: #
- 3 x query_by_jid: Material JVASP-# not found
