# AGAPI tool-selection benchmark: runs

Setup: model=gemma-4-26b, temperature=0.1, dispatch=full, max_iterations=15, agapi_git=661a6de, api_base=https://atomgpt.org

- Tasks: 42, runs: 126 (excluded 0 runs lost to platform outages)
- Tool-selection accuracy (acceptable path satisfied): 124/126 (98%), 95% CI 94-100%
- Tool-selection accuracy excluding runs aborted by an invalid call (selection not completed): 124/126 (98%)
- Runs that called a tool outside every acceptable path (wrong or hallucinated tool): 0/126 (0%); hallucinated tool names: 4
- First tool acceptable: 117/126 (93%)
- Strict (no extraneous tools): 104/126 (83%)
- Calls syntactically valid (JSON, name, schema): 442/463 (95%)
  - bad JSON 0, malformed name 0, schema-invalid 21
- Calls with valid arguments (syntax + structure + accepted by tool): 401/463 (87%); malformed POSCAR arguments: 18
- Semantic argument checks passed (runs with checkable calls): 84/84 (100%)
- Executed calls returning an error: 199/463 (43%); by cause: rate 109, tool 44, arg 41, no_data 5
- Required steps all executed without error: 104/126 (83%)
- End-to-end success (all criteria): 104/126 (83%)
- Runs with >=1 tool call: 123

## Outcomes

- success: 104
- required_step_failed_tool_error: 11
- required_step_failed_bad_argument: 7
- required_step_failed_rate_limit: 2
- stopped_to_ask: 1
- incomplete_sequence: 1

## By category

| Category | Runs | Selection | First tool | Args (semantic) | Success |
|---|---|---|---|---|---|
| Apply | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 0/3 (0%) |
| Build | 12 | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) |
| Characterize | 15 | 15/15 (100%) | 12/15 (80%) | 6/6 (100%) | 15/15 (100%) |
| Explore | 51 | 51/51 (100%) | 48/51 (94%) | 45/45 (100%) | 50/51 (98%) |
| Off-topic | 3 | 3/3 (100%) | 3/3 (100%) | n/a | 3/3 (100%) |
| Predict | 24 | 23/24 (96%) | 21/24 (88%) | 3/3 (100%) | 15/24 (62%) |
| Validate | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) |
| Workflow | 15 | 14/15 (93%) | 15/15 (100%) | 12/12 (100%) | 6/15 (40%) |

## Per task

| Task | Sel | Outcomes | Tools (rep 0) |
|---|---|---|---|
| A01 | 3/3 | required_step_failed_tool_error:3 | protein_fold |
| B01 | 3/3 | success:3 | query_by_jid > make_supercell |
| B02 | 3/3 | success:3 | query_by_formula > query_by_jid > query_by_jid > make_supercell > create_vacancy |
| B03 | 3/3 | success:3 | query_by_formula > query_by_formula > query_by_formula > query_by_jid > query_by_jid > query_by_jid > generate_interface |
| B04 | 3/3 | success:3 | query_by_formula > query_by_jid > query_by_jid > make_supercell > substitute_atom > alignn_ff_optimize > alignn_predict > alignn_predict |
| C01 | 3/3 | success:3 | generate_xrd_pattern > query_by_jid > generate_xrd_pattern |
| C02 | 3/3 | success:3 | query_by_formula > query_by_jid > query_by_jid > slakonet_bandstructure |
| C03 | 3/3 | success:3 | diffractgpt_predict > pxr_match > xrd_analyze > pxd_match > pxrd_match |
| C04 | 3/3 | success:3 | pxrd_match |
| C05 | 3/3 | success:3 | query_by_formula > query_by_jid > query_by_jid > generate_xrd_pattern |
| E01 | 3/3 | success:3 | query_by_formula > query_by_formula |
| E02 | 3/3 | success:3 | query_by_jid |
| E03 | 3/3 | success:3 | list_jarvis_columns > query_by_property > query_by_property > query_by_property |
| E04 | 3/3 | success:3 | query_by_formula > query_by_jid > query_by_jid > query_by_jid > alignn_predict > alignn_predict > alignn_predict |
| E05 | 3/3 | success:3 | query_by_formula |
| E06 | 3/3 | success:3 | find_extreme |
| E07 | 3/3 | success:3 | query_by_elements > query_by_formula > query_by_formula > query_by_formula > query_by_formula > query_by_formula > query_by_formula > query_by_formula |
| E08 | 3/3 | success:3 | query_by_property |
| E09 | 3/3 | success:3 | query_by_property |
| E10 | 3/3 | success:3 | query_by_property |
| E11 | 3/3 | success:3 | query_by_formula > query_by_formula |
| E12 | 3/3 | success:3 | query_by_formula > query_by_formula > query_by_jid > query_by_jid |
| E13 | 3/3 | success:3 | query_by_property > list_jarvis_columns > list_jarvis_columns > query_by_property > query_by_property > query_by_property > query_by_property > query_by_property |
| E14 | 3/3 | success:3 | query_by_jid |
| E15 | 3/3 | success:3 | query_mp > query_oqmd > query_by_formula |
| E16 | 3/3 | success:2, required_step_failed_rate_limit:1 | search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv |
| E17 | 3/3 | success:3 | search_crossref > search_arxiv > search_crossref > search_crossref |
| E18 | 3/3 | success:3 | query_by_formula > query_by_jid > query_by_property > query_by_formula > query_by_jid > alignn_predict |
| N01 | 3/3 | success:3 | - |
| P01 | 3/3 | success:2, required_step_failed_rate_limit:1 | alignn_predict |
| P02 | 3/3 | success:3 | alignn_predict |
| P03 | 3/3 | required_step_failed_bad_argument:3 | alignn_ff_optimize > alignn_ff_relax > alignn_ff_single_point > alignn_ff_optimize |
| P04 | 3/3 | success:3 | alignn_ff_single_point |
| P05 | 2/3 | stopped_to_ask:1, required_step_failed_bad_argument:2 | alignn_ff_md |
| P06 | 3/3 | success:1, required_step_failed_bad_argument:2 | alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict > alignn_predict |
| P07 | 3/3 | success:3 | query_by_formula > query_by_formula > battery_predict > battery_predict |
| P08 | 3/3 | success:3 | query_by_formula > query_by_jid > alignn_predict > alignn_predict |
| W01 | 3/3 | required_step_failed_tool_error:3 | query_by_formula > query_by_jid > query_by_jid > make_supercell > substitute_atom > generate_xrd_pattern > alignn_ff_optimize > alignn_ff_relax > alignn_predict > slakonet_bandstructure |
| W02 | 3/3 | required_step_failed_tool_error:3 | query_by_formula > query_by_jid > query_by_jid > make_supercell > create_vacancy > alignn_ff_optimize > alignn_ff_relax > alignn_predict > slakonet_bandstructure |
| W03 | 2/3 | required_step_failed_tool_error:2, incomplete_sequence:1 | query_by_property > list_jarvis_columns > query_by_property > query_by_elements > query_by_jid > query_by_jid > alignn_ff_relax > alignn_ff_optimize > slakonet_bandstructure > generate_xrd_pattern |
| W04 | 3/3 | success:3 | query_by_jid > make_supercell > create_vacancy > alignn_predict |
| W05 | 3/3 | success:3 | query_by_formula |

## Execution errors

- 42 x query_by_jid: API error (#): {"detail":"Please wait #.#s between queries."}
- 22 x alignn_predict: HTTP #: {"detail":"Error: could not convert string to float: '#.#\"'"}
- 15 x query_by_formula: API error (#): {"detail":"Please wait #.#s between queries."}
- 14 x alignn_predict: HTTP #: {"detail":"Please wait #.#s between queries."}
- 14 x alignn_ff_optimize: ALIGNN-FF optimize error: Client error '# Unprocessable Entity' for ur
- 12 x query_by_property: API error (#): {"detail":"Please wait #.#s between queries."}
- 12 x alignn_ff_relax: ALIGNN-FF failed: #
- 7 x search_arxiv: ArXiv search error: API error (#): {"detail":"Please wait #.#s between queri
- 6 x list_jarvis_columns: Column listing error: API error (#): {"detail":"Please wait #.#s betw
- 6 x slakonet_bandstructure: SlakoNet failed: #
- 4 x alignn_ff_md: ALIGNN-FF MD error: Client error '# Unprocessable Entity' for url 'https://a
- 3 x protein_fold: Protein folding failed: #
- 3 x alignn_ff_optimize: ALIGNN-FF optimize error: Client error '# Too Many Requests' for url '
- 3 x generate_xrd_pattern: XRD generation error: list index out of range
- 3 x diffractgpt_predict: 'str' object has no attribute 'get'
