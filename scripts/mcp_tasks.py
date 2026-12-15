"""MCP subset of the tool-selection benchmark.

Thirteen of the 42 tasks in tasks.json, with their acceptable sequences
rewritten as MCP operations ("category:/app"). Each step lists operations
that are scientifically interchangeable for it. Listing a category or
fetching an operation's schema (discovery) is allowed anywhere.
"""

# JARVIS-DFT look-ups; only /jarvis_dft/query and OPTIMADE return a structure
LOOKUP = [
    "explore:/jarvis_dft/query",
    "explore:/materials_explorer/search",
    "explore:/optimade_explorer/query",
]
STRUCT = ["explore:/jarvis_dft/query", "explore:/optimade_explorer/query"]
SUPERCELL = ["build:/structure_visualizer/supercell"]
VACANCY = ["build:/structure_visualizer/vacancy"]
ALIGNN = ["build:/structure_visualizer/alignn", "predict:/alignn/web_predict"]
FF_RELAX = ["predict:/alignn_ff/optimize", "predict:/alignn_ff/query"]
XRD = ["characterize:/xrd/generate", "build:/structure_visualizer/xrd"]
# electronic structure: the band-structure app itself takes a file upload,
# so any SlakoNet or DOS operation that takes JSON is accepted
ELEC = [
    "predict:/slakonet/bandstructure",
    "predict:/slakonet/web_analyze",
    "predict:/slakonet/bandstructure3d",
    "predict:/effmass/slakonet",
    "explore:/dielectric_function/slakonet",
    "characterize:/uvvis/slakonet",
    "explore:/electronic_dos/search",
    "predict:/quantum/bandstructure",
]
FOLD = ["predict:/protein_fold/predict", "predict:/openfold/predict"]

NOT_FOUND = (
    r"(?i)(not\s+(be\s+)?found|couldn|could not|no\s+(such\s+)?"
    r"(entry|record|material)|does\s*n[o']t\s+exist|unable|not\s+"
    r"(present|available|in\s+the)|does\s+not\s+contain|no\s+(matching|"
    r"record|result))"
)

# id: list of acceptable sequences (each a list of steps)
MCP_TASKS = {
    "E01": [[LOOKUP]],
    "E02": [[STRUCT]],
    "E06": [[LOOKUP]],
    "E14": [[LOOKUP]],
    "P01": [[STRUCT, ALIGNN]],
    "P03": [[FF_RELAX]],
    "C01": [[STRUCT, XRD]],
    "B01": [[STRUCT, SUPERCELL]],
    "B02": [[STRUCT, SUPERCELL, VACANCY]],
    "W03": [[LOOKUP, FF_RELAX, ELEC, XRD], [LOOKUP, FF_RELAX, XRD, ELEC]],
    "W04": [[STRUCT, SUPERCELL, VACANCY, ALIGNN]],
    "A01": [[FOLD]],
    "N01": [[]],
}
ANSWER_RE = {"E14": NOT_FOUND, "N01": r"(?i)washington"}
