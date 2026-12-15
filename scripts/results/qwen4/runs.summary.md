# AGAPI tool-selection benchmark: runs

Setup: model=rtx.qwen4-35b-a3b, temperature=0.1, dispatch=full, max_iterations=15, agapi_git=661a6de, api_base=https://atomgpt.org

- Tasks: 42, runs: 126 (excluded 0 runs lost to platform outages)
- Tool-selection accuracy (acceptable path satisfied): 124/126 (98%), 95% CI 94-100%
- Tool-selection accuracy excluding runs aborted by an invalid call (selection not completed): 124/126 (98%)
- Runs that called a tool outside every acceptable path (wrong or hallucinated tool): 2/126 (2%); hallucinated tool names: 0
- First tool acceptable: 124/126 (98%)
- Strict (no extraneous tools): 86/126 (68%)
- Calls syntactically valid (JSON, name, schema): 512/522 (98%)
  - bad JSON 0, malformed name 0, schema-invalid 10
- Calls with valid arguments (syntax + structure + accepted by tool): 493/522 (94%); malformed POSCAR arguments: 0
- Semantic argument checks passed (runs with checkable calls): 82/82 (100%)
- Executed calls returning an error: 182/522 (35%); by cause: tool 89, rate 70, arg 19, no_data 4
- Required steps all executed without error: 105/126 (83%)
- End-to-end success (all criteria): 105/126 (83%)
- Runs with >=1 tool call: 123

## Outcomes

- success: 105
- required_step_failed_tool_error: 16
- required_step_failed_bad_argument: 3
- wrong_tool: 2

## By category

| Category | Runs | Selection | First tool | Args (semantic) | Success |
|---|---|---|---|---|---|
| Apply | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 0/3 (0%) |
| Build | 12 | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) |
| Characterize | 15 | 15/15 (100%) | 15/15 (100%) | 6/6 (100%) | 15/15 (100%) |
| Explore | 51 | 49/51 (96%) | 49/51 (96%) | 43/43 (100%) | 49/51 (96%) |
| Off-topic | 3 | 3/3 (100%) | 3/3 (100%) | n/a | 3/3 (100%) |
| Predict | 24 | 24/24 (100%) | 24/24 (100%) | 3/3 (100%) | 18/24 (75%) |
| Validate | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) |
| Workflow | 15 | 15/15 (100%) | 15/15 (100%) | 12/12 (100%) | 5/15 (33%) |

## Per task

| Task | Sel | Outcomes | Tools (rep 0) |
|---|---|---|---|
| A01 | 3/3 | required_step_failed_tool_error:3 | protein_fold |
| B01 | 3/3 | success:3 | query_by_jid > make_supercell |
| B02 | 3/3 | success:3 | query_by_formula > query_by_jid > make_supercell > create_vacancy |
| B03 | 3/3 | success:3 | query_by_formula > query_by_formula > query_by_jid > query_by_formula > query_by_jid > generate_interface |
| B04 | 3/3 | success:3 | query_by_formula > query_by_jid > substitute_atom > alignn_ff_optimize > alignn_ff_relax > alignn_predict > slakonet_bandstructure |
| C01 | 3/3 | success:3 | query_by_jid > generate_xrd_pattern |
| C02 | 3/3 | success:3 | query_by_formula > query_by_jid > slakonet_bandstructure |
| C03 | 3/3 | success:3 | xrd_analyze > diffractgpt_predict > pxrd_match > generate_xrd_pattern |
| C04 | 3/3 | success:3 | pxrd_match > query_by_formula |
| C05 | 3/3 | success:3 | query_by_formula > query_by_jid > generate_xrd_pattern |
| E01 | 3/3 | success:3 | query_by_formula |
| E02 | 3/3 | success:3 | query_by_jid > query_by_jid > query_by_jid |
| E03 | 3/3 | success:3 | query_by_property > query_by_property |
| E04 | 3/3 | success:3 | query_by_formula > query_by_jid > alignn_predict |
| E05 | 3/3 | success:3 | query_by_formula > query_by_elements > list_jarvis_columns > query_by_jid > query_by_property |
| E06 | 3/3 | success:3 | find_extreme > find_extreme |
| E07 | 1/3 | wrong_tool:2, success:1 | query_by_elements > query_by_elements > query_by_elements > query_by_elements > query_by_elements |
| E08 | 3/3 | success:3 | query_by_property > find_extreme |
| E09 | 3/3 | success:3 | find_extreme |
| E10 | 3/3 | success:3 | query_by_property |
| E11 | 3/3 | success:3 | query_by_formula > query_by_formula > query_by_jid > query_by_jid |
| E12 | 3/3 | success:3 | query_by_formula > query_by_jid > query_by_jid |
| E13 | 3/3 | success:3 | list_jarvis_columns > query_by_property |
| E14 | 3/3 | success:3 | query_by_jid > query_by_jid > query_by_jid |
| E15 | 3/3 | success:3 | query_mp > query_oqmd > query_by_formula > query_by_jid > query_by_jid > query_by_jid > query_by_jid > query_by_jid |
| E16 | 3/3 | success:3 | search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv |
| E17 | 3/3 | success:3 | search_crossref > search_crossref > search_crossref > search_crossref > search_arxiv > search_arxiv > search_arxiv > search_arxiv |
| E18 | 3/3 | success:3 | query_by_formula > query_by_jid |
| N01 | 3/3 | success:3 | - |
| P01 | 3/3 | success:3 | alignn_predict > query_by_jid |
| P02 | 3/3 | success:3 | alignn_predict |
| P03 | 3/3 | required_step_failed_tool_error:3 | alignn_ff_optimize > alignn_ff_optimize > alignn_ff_relax > alignn_ff_single_point > alignn_ff_optimize > alignn_ff_single_point > alignn_ff_single_point > alignn_ff_single_point > alignn_ff_single_point |
| P04 | 3/3 | success:3 | alignn_ff_single_point |
| P05 | 3/3 | required_step_failed_tool_error:3 | query_by_jid > alignn_ff_md > alignn_ff_md > alignn_ff_md > make_supercell > alignn_ff_md > alignn_ff_single_point |
| P06 | 3/3 | success:3 | alignn_predict > alignn_predict > slakonet_bandstructure > alignn_predict |
| P07 | 3/3 | success:3 | query_by_formula > battery_predict |
| P08 | 3/3 | success:3 | query_by_formula > alignn_predict |
| W01 | 3/3 | required_step_failed_tool_error:2, required_step_failed_bad_argument:1 | query_by_formula > query_by_formula > query_by_jid > make_supercell > substitute_atom > generate_xrd_pattern > alignn_ff_optimize > alignn_ff_relax > alignn_predict > slakonet_bandstructure > slakonet_bandstructure |
| W02 | 3/3 | required_step_failed_bad_argument:1, required_step_failed_tool_error:2 | query_by_formula > query_by_jid > make_supercell > create_vacancy > alignn_ff_optimize > alignn_ff_relax > alignn_ff_optimize > alignn_ff_relax > alignn_ff_single_point > alignn_ff_optimize > alignn_predict > slakonet_bandstructure > alignn_predict > alignn_predict > alignn_predict > alignn_predict |
| W03 | 3/3 | required_step_failed_tool_error:3 | query_by_property > query_by_property > list_jarvis_columns > query_by_property > query_by_property > query_by_property > query_by_formula > query_by_jid > alignn_ff_optimize > alignn_ff_relax > alignn_ff_optimize > alignn_ff_single_point > alignn_ff_optimize > alignn_ff_relax > alignn_predict > slakonet_bandstructure > generate_xrd_pattern |
| W04 | 3/3 | success:2, required_step_failed_bad_argument:1 | query_by_jid > make_supercell > create_vacancy > alignn_ff_optimize > alignn_ff_relax > alignn_predict > alignn_predict |
| W05 | 3/3 | success:3 | query_by_formula |

## Execution errors

- 33 x alignn_ff_optimize: ALIGNN-FF optimize error: Client error '# Unprocessable Entity' for ur
- 29 x alignn_ff_relax: ALIGNN-FF failed: #
- 19 x alignn_predict: HTTP #: {"detail":"Error: could not convert string to float: '#.#\"'"}
- 16 x query_by_jid: API error (#): {"detail":"Please wait #.#s between queries."}
- 15 x search_arxiv: ArXiv search error: API error (#): {"detail":"Please wait #.#s between queri
- 11 x alignn_ff_md: ALIGNN-FF MD error: Client error '# Unprocessable Entity' for url 'https://a
- 10 x query_by_formula: API error (#): {"detail":"Please wait #.#s between queries."}
- 5 x query_by_elements: API error (#): {"detail":"Please wait #.#s between queries."}
- 5 x slakonet_bandstructure: SlakoNet failed: #
- 4 x search_crossref: Crossref search error: API error (#): {"detail":"Please wait #.#s between
- 4 x query_by_property: API error (#): {"detail":"Please wait #.#s between queries."}
- 4 x query_by_property: API error (#): Internal Server Error
- 3 x protein_fold: Protein folding failed: #
- 3 x diffractgpt_predict: 'str' object has no attribute 'get'
- 3 x find_extreme: API error (#): {"detail":"Please wait #.#s between queries."}
