# AGAPI tool-selection benchmark: runs

Setup: model=DeepSeek-V4.1-Flash-1214, temperature=0.1, dispatch=full, max_iterations=15, agapi_git=df03576, api_base=https://atomgpt.org

- Tasks: 42, runs: 126 (excluded 0 runs lost to platform outages)
- Tool-selection accuracy (acceptable path satisfied): 126/126 (100%), 95% CI 97-100%
- Tool-selection accuracy excluding runs aborted by an invalid call (selection not completed): 126/126 (100%)
- Runs that called a tool outside every acceptable path (wrong or hallucinated tool): 0/126 (0%); hallucinated tool names: 0
- First tool acceptable: 126/126 (100%)
- Strict (no extraneous tools): 96/126 (76%)
- Calls syntactically valid (JSON, name, schema): 584/590 (99%)
  - bad JSON 0, malformed name 0, schema-invalid 6
- Calls with valid arguments (syntax + structure + accepted by tool): 577/590 (98%); malformed POSCAR arguments: 0
- Semantic argument checks passed (runs with checkable calls): 84/84 (100%)
- Executed calls returning an error: 83/590 (14%); by cause: rate 54, tool 18, arg 7, no_data 4
- Required steps all executed without error: 122/126 (97%)
- End-to-end success (all criteria): 122/126 (97%)
- Runs with >=1 tool call: 123

## Outcomes

- success: 122
- required_step_failed_tool_error: 4

## By category

| Category | Runs | Selection | First tool | Args (semantic) | Success |
|---|---|---|---|---|---|
| Apply | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 0/3 (0%) |
| Build | 12 | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) |
| Characterize | 15 | 15/15 (100%) | 15/15 (100%) | 6/6 (100%) | 15/15 (100%) |
| Explore | 51 | 51/51 (100%) | 51/51 (100%) | 45/45 (100%) | 51/51 (100%) |
| Off-topic | 3 | 3/3 (100%) | 3/3 (100%) | n/a | 3/3 (100%) |
| Predict | 24 | 24/24 (100%) | 24/24 (100%) | 3/3 (100%) | 24/24 (100%) |
| Validate | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) |
| Workflow | 15 | 15/15 (100%) | 15/15 (100%) | 12/12 (100%) | 14/15 (93%) |

## Per task

| Task | Sel | Outcomes | Tools (rep 0) |
|---|---|---|---|
| A01 | 3/3 | required_step_failed_tool_error:3 | protein_fold > protein_fold |
| B01 | 3/3 | success:3 | query_by_jid > make_supercell |
| B02 | 3/3 | success:3 | query_by_formula > query_by_jid > make_supercell > create_vacancy |
| B03 | 3/3 | success:3 | query_by_formula > query_by_formula > query_by_formula > query_by_jid > query_by_jid > query_by_jid > generate_interface |
| B04 | 3/3 | success:3 | query_by_formula > query_by_jid > make_supercell > substitute_atom > alignn_ff_relax > alignn_ff_optimize > alignn_ff_relax > alignn_predict |
| C01 | 3/3 | success:3 | query_by_jid > generate_xrd_pattern |
| C02 | 3/3 | success:3 | query_by_formula > query_by_jid > slakonet_bandstructure |
| C03 | 3/3 | success:3 | diffractgpt_predict > pxrd_match > generate_xrd_pattern > generate_xrd_pattern > query_by_formula > alignn_predict > alignn_predict |
| C04 | 3/3 | success:3 | pxrd_match > generate_xrd_pattern > query_by_formula |
| C05 | 3/3 | success:3 | query_by_formula > query_by_jid > generate_xrd_pattern |
| E01 | 3/3 | success:3 | query_by_formula |
| E02 | 3/3 | success:3 | query_by_jid |
| E03 | 3/3 | success:3 | list_jarvis_columns > query_by_property |
| E04 | 3/3 | success:3 | query_by_formula > query_by_jid > query_by_jid > find_extreme |
| E05 | 3/3 | success:3 | list_jarvis_columns > query_by_formula > query_by_formula > query_by_jid > query_by_property |
| E06 | 3/3 | success:3 | list_jarvis_columns > find_extreme > find_extreme > find_extreme > query_by_jid |
| E07 | 3/3 | success:3 | query_by_formula > query_by_formula > query_by_formula > query_by_formula |
| E08 | 3/3 | success:3 | list_jarvis_columns > query_by_property > find_extreme > find_extreme |
| E09 | 3/3 | success:3 | list_jarvis_columns > find_extreme > query_by_jid |
| E10 | 3/3 | success:3 | list_jarvis_columns > query_by_property > query_by_property > query_by_property > query_by_elements |
| E11 | 3/3 | success:3 | query_by_formula > query_by_jid > query_by_jid > query_by_jid > query_by_jid > query_by_jid > query_by_jid > query_by_jid > list_jarvis_columns > query_by_jid > query_by_property |
| E12 | 3/3 | success:3 | query_by_formula > query_by_jid |
| E13 | 3/3 | success:3 | list_jarvis_columns > query_by_property > find_extreme |
| E14 | 3/3 | success:3 | query_by_jid > query_by_jid |
| E15 | 3/3 | success:3 | query_mp > query_mp > query_mp |
| E16 | 3/3 | success:3 | search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_crossref > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_crossref > search_crossref > search_arxiv |
| E17 | 3/3 | success:3 | search_crossref > search_crossref > search_crossref > search_crossref > search_arxiv > search_arxiv > search_arxiv > search_arxiv > search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_arxiv > search_arxiv > search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_crossref > search_arxiv > search_crossref > search_crossref |
| E18 | 3/3 | success:3 | query_by_formula > list_jarvis_columns > query_by_jid > list_jarvis_columns > query_by_property |
| N01 | 3/3 | success:3 | - |
| P01 | 3/3 | success:3 | alignn_predict > query_by_jid |
| P02 | 3/3 | success:3 | alignn_predict |
| P03 | 3/3 | success:3 | alignn_ff_optimize |
| P04 | 3/3 | success:3 | alignn_ff_single_point |
| P05 | 3/3 | success:3 | query_by_jid > alignn_ff_md |
| P06 | 3/3 | success:3 | alignn_predict > slakonet_bandstructure > alignn_predict > alignn_predict > alignn_predict |
| P07 | 3/3 | success:3 | query_by_formula > battery_predict |
| P08 | 3/3 | success:3 | query_by_formula > query_by_jid > query_by_jid > list_jarvis_columns > query_by_property |
| W01 | 3/3 | success:3 | query_by_formula > query_by_jid > make_supercell > substitute_atom > generate_xrd_pattern > alignn_ff_optimize > alignn_ff_relax > alignn_predict > slakonet_bandstructure |
| W02 | 3/3 | success:3 | query_by_formula > query_by_jid > make_supercell > create_vacancy > alignn_ff_optimize > alignn_predict > slakonet_bandstructure |
| W03 | 3/3 | required_step_failed_tool_error:1, success:2 | list_jarvis_columns > query_by_property > query_by_formula > query_by_formula > query_by_formula > query_by_formula > query_by_formula > query_by_jid > alignn_ff_optimize > slakonet_bandstructure > generate_xrd_pattern > slakonet_bandstructure > alignn_predict |
| W04 | 3/3 | success:3 | query_by_jid > make_supercell > create_vacancy > alignn_predict |
| W05 | 3/3 | success:3 | query_by_formula |

## Execution errors

- 16 x query_by_jid: API error (#): {"detail":"Please wait #.#s between queries."}
- 11 x query_by_formula: API error (#): {"detail":"Please wait #.#s between queries."}
- 7 x alignn_predict: HTTP #: {"detail":"Error: could not convert string to float: '#.#\"'"}
- 6 x protein_fold: Protein folding failed: #
- 6 x find_extreme: No materials found
- 6 x search_crossref: Crossref search error: API error (#): {"detail":"Please wait #.#s between
- 4 x find_extreme: API error (#): {"detail":"Please wait #.#s between queries."}
- 4 x query_by_property: API error (#): {"detail":"Please wait #.#s between queries."}
- 3 x alignn_ff_relax: ALIGNN-FF failed: #
- 3 x alignn_predict: HTTP #: {"detail":"Please wait #.#s between queries."}
- 3 x query_by_jid: Material JVASP-# not found
- 3 x search_arxiv: ArXiv search error: API error (#): {"detail":"Please wait #.#s between queri
- 3 x search_crossref: Crossref search error: API error (#): {"error":"Crossref error #"}
- 3 x list_jarvis_columns: Column listing error: API error (#): {"detail":"Please wait #.#s betw
- 2 x slakonet_bandstructure: SlakoNet failed: #
