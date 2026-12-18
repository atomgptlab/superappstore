# AGAPI tool-selection benchmark: runs

Setup: model=qwen4-35b-a3b, temperature=0.1, dispatch=full, max_iterations=15, agapi_git=df03576, api_base=https://atomgpt.org

- Tasks: 42, runs: 126 (excluded 0 runs lost to platform outages)
- Tool-selection accuracy (acceptable path satisfied): 123/126 (98%), 95% CI 93-99%
- Tool-selection accuracy excluding runs aborted by an invalid call (selection not completed): 123/126 (98%)
- Runs that called a tool outside every acceptable path (wrong or hallucinated tool): 3/126 (2%); hallucinated tool names: 0
- First tool acceptable: 123/126 (98%)
- Strict (no extraneous tools): 96/126 (76%)
- Calls syntactically valid (JSON, name, schema): 415/422 (98%)
  - bad JSON 0, malformed name 0, schema-invalid 7
- Calls with valid arguments (syntax + structure + accepted by tool): 400/422 (95%); malformed POSCAR arguments: 3
- Semantic argument checks passed (runs with checkable calls): 81/81 (100%)
- Executed calls returning an error: 52/422 (12%); by cause: rate 20, arg 15, tool 13, no_data 4
- Required steps all executed without error: 120/126 (95%)
- End-to-end success (all criteria): 120/126 (95%)
- Runs with >=1 tool call: 123

## Outcomes

- success: 120
- required_step_failed_tool_error: 3
- wrong_tool: 3

## By category

| Category | Runs | Selection | First tool | Args (semantic) | Success |
|---|---|---|---|---|---|
| Apply | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 0/3 (0%) |
| Build | 12 | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) |
| Characterize | 15 | 15/15 (100%) | 15/15 (100%) | 6/6 (100%) | 15/15 (100%) |
| Explore | 51 | 48/51 (94%) | 48/51 (94%) | 42/42 (100%) | 48/51 (94%) |
| Off-topic | 3 | 3/3 (100%) | 3/3 (100%) | n/a | 3/3 (100%) |
| Predict | 24 | 24/24 (100%) | 24/24 (100%) | 3/3 (100%) | 24/24 (100%) |
| Validate | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) |
| Workflow | 15 | 15/15 (100%) | 15/15 (100%) | 12/12 (100%) | 15/15 (100%) |

## Per task

| Task | Sel | Outcomes | Tools (rep 0) |
|---|---|---|---|
| A01 | 3/3 | required_step_failed_tool_error:3 | protein_fold > protein_fold |
| B01 | 3/3 | success:3 | query_by_jid > make_supercell |
| B02 | 3/3 | success:3 | query_by_formula > query_by_jid > make_supercell > create_vacancy |
| B03 | 3/3 | success:3 | query_by_formula > query_by_formula > query_by_jid > query_by_formula > query_by_jid > generate_interface > alignn_ff_optimize > alignn_ff_optimize > alignn_ff_optimize > alignn_ff_single_point > alignn_predict |
| B04 | 3/3 | success:3 | query_by_formula > query_by_jid > make_supercell > substitute_atom > alignn_ff_optimize > alignn_predict |
| C01 | 3/3 | success:3 | query_by_jid > generate_xrd_pattern |
| C02 | 3/3 | success:3 | query_by_formula > query_by_jid > slakonet_bandstructure |
| C03 | 3/3 | success:3 | xrd_analyze > pxrd_match > diffractgpt_predict > generate_xrd_pattern |
| C04 | 3/3 | success:3 | pxrd_match > generate_xrd_pattern |
| C05 | 3/3 | success:3 | query_by_formula > query_by_jid > generate_xrd_pattern |
| E01 | 3/3 | success:3 | query_by_formula |
| E02 | 3/3 | success:3 | query_by_jid |
| E03 | 3/3 | success:3 | list_jarvis_columns > query_by_property |
| E04 | 3/3 | success:3 | query_by_formula > query_by_jid > query_by_property |
| E05 | 3/3 | success:3 | query_by_formula > query_by_elements > list_jarvis_columns > query_by_property |
| E06 | 3/3 | success:3 | find_extreme |
| E07 | 0/3 | wrong_tool:3 | query_by_elements > query_by_elements > query_by_elements > query_by_elements |
| E08 | 3/3 | success:3 | query_by_property |
| E09 | 3/3 | success:3 | find_extreme > query_by_jid |
| E10 | 3/3 | success:3 | query_by_property |
| E11 | 3/3 | success:3 | query_by_formula |
| E12 | 3/3 | success:3 | query_by_formula > query_by_jid |
| E13 | 3/3 | success:3 | list_jarvis_columns > query_by_property |
| E14 | 3/3 | success:3 | query_by_jid |
| E15 | 3/3 | success:3 | query_mp > query_mp > query_oqmd > query_mp > query_by_formula > query_by_jid |
| E16 | 3/3 | success:3 | search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_crossref |
| E17 | 3/3 | success:3 | search_crossref > search_crossref > search_crossref > search_arxiv > search_arxiv > search_crossref |
| E18 | 3/3 | success:3 | query_by_formula > query_by_jid > list_jarvis_columns > query_by_property |
| N01 | 3/3 | success:3 | - |
| P01 | 3/3 | success:3 | alignn_predict > query_by_jid |
| P02 | 3/3 | success:3 | alignn_predict |
| P03 | 3/3 | success:3 | alignn_ff_optimize |
| P04 | 3/3 | success:3 | alignn_ff_single_point |
| P05 | 3/3 | success:3 | query_by_jid > alignn_ff_md |
| P06 | 3/3 | success:3 | alignn_predict > slakonet_bandstructure > alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_ff_single_point > alignn_predict |
| P07 | 3/3 | success:3 | query_by_formula > battery_predict |
| P08 | 3/3 | success:3 | query_by_formula > query_by_jid > query_by_property |
| W01 | 3/3 | success:3 | query_by_formula > query_by_jid > make_supercell > substitute_atom > generate_xrd_pattern > alignn_ff_optimize > alignn_ff_relax > alignn_predict > slakonet_bandstructure |
| W02 | 3/3 | success:3 | query_by_formula > query_by_jid > make_supercell > create_vacancy > alignn_ff_optimize > alignn_predict > slakonet_bandstructure |
| W03 | 3/3 | success:3 | query_by_property > query_by_formula > query_by_formula > query_by_jid > alignn_ff_optimize > slakonet_bandstructure > generate_xrd_pattern |
| W04 | 3/3 | success:3 | query_by_jid > make_supercell > create_vacancy > alignn_ff_optimize > alignn_predict |
| W05 | 3/3 | success:3 | query_by_formula |

## Execution errors

- 12 x alignn_predict: HTTP #: {"detail":"Error: could not convert string to float: '#.#\"'"}
- 6 x protein_fold: Protein folding failed: #
- 5 x query_by_formula: API error (#): {"detail":"Please wait #.#s between queries."}
- 4 x query_by_jid: API error (#): {"detail":"Please wait #.#s between queries."}
- 4 x query_by_elements: API error (#): {"detail":"Please wait #.#s between queries."}
- 3 x alignn_ff_optimize: {'type': 'error', 'detail': 'Computation exceeded the #s limit. Try sm
- 3 x query_by_jid: Material JVASP-# not found
- 2 x query_by_property: API error (#): {"detail":"Please wait #.#s between queries."}
- 2 x query_oqmd: OQMD query error: API error (#): {"detail":"Something went wrong on the server
- 2 x search_arxiv: ArXiv search error: API error (#): {"detail":"Please wait #.#s between queri
- 1 x alignn_ff_relax: ALIGNN-FF failed: #
- 1 x query_oqmd: OQMD query error: API error (#): {"error":"OQMD OPTIMADE error #","details":"<
- 1 x search_crossref: Crossref search error: API error (#): {"detail":"Please wait #.#s between
- 1 x query_by_property: API error (#): {"detail":"Unknown property column: magnetic_moment"}
- 1 x alignn_predict: HTTP #: {"detail":"Error: could not convert string to float: 'Ge'"}
