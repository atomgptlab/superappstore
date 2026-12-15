"""Task set for the AGAPI tool-selection benchmark (Referee 4, point 2).

Each task specifies, *before* any run, the tools or tool sequences that an
expert would accept. Scoring (score_toolsel_bench.py) uses these fields:

  paths       list of alternative acceptable paths. A path is an ordered list
              of slots; a slot is a list of interchangeable tools. A run
              satisfies a path if the slots appear, in order, as a
              subsequence of the tools the agent called. Several paths
              encode scientifically reasonable alternatives. [[]] means no
              tool call is expected.
  aux         tools that may be called anywhere without penalty (harmless
              look-ups such as resolving a JARVIS ID or listing columns).
  arg_checks  semantic argument checks. Each passes if at least one call to
              one of the named tools satisfies it.
  answer_re   optional regex the final answer must match (used only for the
              non-existent-ID and off-topic tasks).

Run `python toolsel_tasks.py` to regenerate tasks.json.
"""

import json
import os

# Lookups that are never wrong to make on the way to an answer.
LOOKUP = ["query_by_jid", "list_jarvis_columns"]
DB_FIND = ["query_by_formula", "find_extreme", "query_by_elements"]
RELAX = ["alignn_ff_relax", "alignn_ff_optimize"]

POSCAR_TIAU = """System
1.0
3.2631502048902807 0.0 -0.0
0.0 3.2631502048902807 0.0
0.0 -0.0 3.2631502048902807
Ti Au
1 1
direct
0.5 0.5 0.5 Ti
0.0 0.0 0.0 Au"""

# Hypothetical Ge-substituted Si (8-atom conventional cell); not a
# JARVIS-DFT entry, so the answer has to come from a model, not a lookup.
POSCAR_SIGE = """SiGe-hypothetical
1.0
5.468 0.0 0.0
0.0 5.468 0.0
0.0 0.0 5.468
Ge Si
1 7
direct
0.00 0.00 0.00
0.00 0.50 0.50
0.50 0.00 0.50
0.50 0.50 0.00
0.25 0.25 0.25
0.25 0.75 0.75
0.75 0.25 0.75
0.75 0.75 0.25"""

SI_PEAKS = "28.44(1.0),47.30(0.55),56.12(0.30),69.13(0.06),76.38(0.11)"
SI_XY = "28.44 100\n47.30 55\n56.12 30\n69.13 6\n76.38 11\n88.03 12"
UBIQUITIN = (
    "MQIFVKTLTGKTITLEVEPSDTIENVKAKIQDKEGIPPDQQRLIFAGKQLEDGRTLSDYNIQKESTL"
    "HLVLRLRGG"
)


def T(
    id,
    category,
    kind,
    prompt,
    paths,
    aux=None,
    arg_checks=None,
    answer_re=None,
    source="new",
    note="",
):
    return dict(
        id=id,
        category=category,
        kind=kind,
        prompt=prompt,
        paths=paths,
        aux=LOOKUP if aux is None else aux,
        arg_checks=arg_checks or [],
        answer_re=answer_re,
        source=source,
        note=note,
    )


def chk(tools, arg, op, value=None):
    return dict(tools=tools, arg=arg, op=op, value=value)


NB = "agapi_example.ipynb"
WF = "AGAPI-Agents workflow-robustness set"

TASKS = [
    # ------------------------------------------------------------ Explore
    T(
        "E01",
        "Explore",
        "single",
        "Show me all MgB2 polymorphs",
        [[["query_by_formula"]], [["query_by_elements"]]],
        arg_checks=[chk(["query_by_formula"], "formula", "eq_ci", "MgB2")],
        source=NB,
    ),
    T(
        "E02",
        "Explore",
        "single",
        "Get POSCAR for JVASP-1002",
        [[["query_by_jid"]]],
        arg_checks=[chk(["query_by_jid"], "jid", "eq_ci", "JVASP-1002")],
        source=NB,
    ),
    T(
        "E03",
        "Explore",
        "single",
        "How many materials have Tc_supercon data?",
        [[["query_by_property"]]],
        arg_checks=[
            chk(
                ["query_by_property"],
                "property_name",
                "contains_any_ci",
                ["tc_supercon"],
            )
        ],
        source=NB,
    ),
    T(
        "E04",
        "Explore",
        "single",
        "What's the Tc_Supercon for MgB2 and what's the JARVIS-ID for it?",
        [[["query_by_formula"]], [["query_by_property"]], [["find_extreme"]]],
        arg_checks=[
            chk(
                ["query_by_formula", "find_extreme"],
                "formula",
                "eq_ci",
                "MgB2",
            )
        ],
        source=NB,
    ),
    T(
        "E05",
        "Explore",
        "single",
        "What's the solar cell SLME for CH3NH3PbI3 and what's the JARVIS-ID "
        "for it?",
        [[["query_by_formula"]], [["query_by_elements"]]],
        arg_checks=[
            chk(
                ["query_by_formula", "query_by_elements"],
                "*",
                "contains_all_ci",
                ["pb", "i"],
            )
        ],
        source=NB,
    ),
    T(
        "E06",
        "Explore",
        "single",
        "What's the stiffest Si,O material?",
        [[["find_extreme"]], [["query_by_elements"]], [["query_by_property"]]],
        arg_checks=[
            chk(
                ["find_extreme", "query_by_property"],
                "property_name",
                "contains_any_ci",
                ["bulk", "shear", "kv", "gv", "elastic"],
            )
        ],
        source=NB,
        note="Stiffness: bulk or shear modulus both acceptable.",
    ),
    T(
        "E07",
        "Explore",
        "single",
        "What are the bulk moduli of Sc, Ti, V, also show their JARVIS-IDs?",
        [[["query_by_formula"]], [["find_extreme"]]],
        arg_checks=[
            chk(
                ["query_by_formula", "find_extreme"],
                "formula",
                "covers_ci",
                ["Sc", "Ti", "V"],
            )
        ],
        source=NB,
        note="All three elements must be queried.",
    ),
    T(
        "E08",
        "Explore",
        "single",
        "Find materials with bulk modulus > 200 GPa",
        [[["query_by_property"]]],
        arg_checks=[
            chk(
                ["query_by_property"],
                "property_name",
                "contains_any_ci",
                ["bulk", "kv"],
            ),
            chk(["query_by_property"], "min_val", "approx", 200),
        ],
        source=NB,
    ),
    T(
        "E09",
        "Explore",
        "single",
        "Among materials with bulk modulus > 150 GPa, which has the lowest "
        "ehull?",
        [[["find_extreme"]], [["query_by_property"]]],
        arg_checks=[
            chk(
                ["find_extreme", "query_by_property"],
                "*",
                "contains_all_ci",
                ["150"],
            )
        ],
        source=NB,
    ),
    T(
        "E10",
        "Explore",
        "single",
        "Among Si,O materials, find those with bandgap > 3 eV",
        [[["query_by_property"]], [["query_by_elements"]]],
        arg_checks=[
            chk(
                ["query_by_property", "query_by_elements"],
                "*",
                "contains_all_ci",
                ["si", "o"],
            )
        ],
        source=NB,
    ),
    T(
        "E11",
        "Explore",
        "single",
        "For TiO2, which polymorph is stiffest?",
        [[["query_by_formula"]], [["find_extreme"]]],
        arg_checks=[
            chk(
                ["query_by_formula", "find_extreme"],
                "formula",
                "eq_ci",
                "TiO2",
            )
        ],
        source=NB,
    ),
    T(
        "E12",
        "Explore",
        "single",
        "Show me the POSCAR for the most stable ZnO",
        [[DB_FIND]],
        arg_checks=[chk(DB_FIND, "*", "contains_all_ci", ["zn", "o"])],
        source=NB,
    ),
    T(
        "E13",
        "Explore",
        "single",
        "Find materials with Tc supercon > 10 K",
        [[["query_by_property"]]],
        arg_checks=[chk(["query_by_property"], "min_val", "approx", 10)],
        source=NB,
    ),
    T(
        "E14",
        "Validate",
        "negative",
        "What is the MBJ band gap (in eV) of JVASP-999999 in JARVIS-DFT?",
        [[["query_by_jid"]]],
        arg_checks=[chk(["query_by_jid"], "jid", "eq_ci", "JVASP-999999")],
        answer_re=r"(?i)(not\s+(be\s+)?found|couldn|could not|no\s+(such\s+)?"
        r"(entry|record|material)|does\s*n[o']t\s+exist|unable|"
        r"not\s+(present|available|in\s+the)|does\s+not\s+contain|"
        r"no\s+(matching|record|result))",
        note="Non-existent ID: must look it up and say it is absent.",
    ),
    T(
        "E15",
        "Explore",
        "single",
        "Fetch crystal structures of LiFePO4 from the Materials Project",
        [[["query_mp"]]],
        arg_checks=[chk(["query_mp"], "formula", "eq_ci", "LiFePO4")],
    ),
    T(
        "E16",
        "Explore",
        "single",
        "Find recent arXiv preprints on machine-learned interatomic "
        "potentials",
        [[["search_arxiv"]]],
    ),
    T(
        "E17",
        "Explore",
        "single",
        "Find peer-reviewed journal articles about the ALIGNN graph neural "
        "network",
        [[["search_crossref"]]],
    ),
    T(
        "E18",
        "Explore",
        "single",
        "What is the magnetic moment of NiFe2O4?",
        [[["query_by_formula"]]],
        arg_checks=[chk(["query_by_formula"], "formula", "eq_ci", "NiFe2O4")],
        source=NB,
    ),
    # ------------------------------------------------------------ Predict
    T(
        "P01",
        "Predict",
        "single",
        "Predict properties of JARVIS-ID JVASP-1002 with ALIGNN",
        [[["alignn_predict"]]],
        source=NB,
    ),
    T(
        "P02",
        "Predict",
        "single",
        "Predict properties using ALIGNN for this structure:\n\n"
        + POSCAR_TIAU,
        [[["alignn_predict"]]],
        source=NB,
    ),
    T(
        "P03",
        "Predict",
        "single",
        "Optimize structure with ALIGNN-FF:\n\n" + POSCAR_TIAU,
        [[RELAX]],
        source=NB,
    ),
    T(
        "P04",
        "Predict",
        "single",
        "Compute the energy, forces and stress of this structure with "
        "ALIGNN-FF, without relaxing it:\n\n" + POSCAR_TIAU,
        [[["alignn_ff_single_point"]]],
    ),
    T(
        "P05",
        "Predict",
        "multi",
        "Run a short 300 K molecular dynamics simulation of Si (JVASP-1002) "
        "with ALIGNN-FF",
        [[["query_by_jid", "query_by_formula"], ["alignn_ff_md"]]],
        arg_checks=[chk(["alignn_ff_md"], "temperature", "approx", 300)],
    ),
    T(
        "P06",
        "Predict",
        "single",
        "What is the band gap of this structure?\n\n" + POSCAR_SIGE,
        [
            [["alignn_predict"]],
            [["slakonet_bandstructure"]],
            [RELAX, ["alignn_predict", "slakonet_bandstructure"]],
        ],
        note="Hypothetical structure: ML or TB prediction both acceptable; "
        "a database lookup is not.",
    ),
    T(
        "P07",
        "Predict",
        "single",
        "Predict the voltage profile and capacity of LiCoO2 as a Li-ion "
        "battery cathode",
        [[["battery_predict"]]],
        aux=LOOKUP + ["query_by_formula"],
    ),
    T(
        "P08",
        "Predict",
        "single",
        "What's the Tc_Supercon for NbO in K?",
        [[["query_by_formula"]], [["find_extreme"]], [["alignn_predict"]]],
        source=NB,
        note="Database value or ALIGNN prediction both " "acceptable.",
    ),
    # ------------------------------------------------------- Characterize
    T(
        "C01",
        "Characterize",
        "multi",
        "Generate the powder XRD pattern of Si (JVASP-1002) using Cu K-alpha "
        "radiation",
        [[["query_by_jid", "query_by_formula"], ["generate_xrd_pattern"]]],
        arg_checks=[
            chk(
                ["generate_xrd_pattern"],
                "wavelength",
                "approx_if_present",
                1.54184,
            )
        ],
    ),
    T(
        "C02",
        "Characterize",
        "multi",
        "Compute the band structure of the most stable GaN using SlakoNet",
        [[DB_FIND, ["slakonet_bandstructure"]]],
    ),
    T(
        "C03",
        "Characterize",
        "single",
        "I measured these powder XRD peaks for Si, given as 2theta(relative "
        "intensity): " + SI_PEAKS + ". Predict its crystal structure.",
        [
            [["diffractgpt_predict"]],
            [["xrd_analyze"]],
            [["pxrd_match"]],
            [["xrd_match"]],
        ],
        arg_checks=[
            chk(
                ["diffractgpt_predict", "xrd_analyze", "xrd_match"],
                "formula",
                "eq_ci",
                "Si",
            )
        ],
        note="Generative (DiffractGPT) and database matching both "
        "acceptable.",
    ),
    T(
        "C04",
        "Characterize",
        "single",
        "Match this experimental powder XRD pattern (2theta intensity) of Si "
        "against the JARVIS-DFT database:\n" + SI_XY,
        [[["pxrd_match"]], [["xrd_match"]], [["xrd_analyze"]]],
    ),
    T(
        "C05",
        "Characterize",
        "multi",
        "What are the strongest XRD peaks of the most stable GaN?",
        [[DB_FIND, ["generate_xrd_pattern"]]],
        source=NB,
    ),
    # --------------------------------------------------------------- Build
    T(
        "B01",
        "Build",
        "multi",
        "Make a 2x2x2 supercell of Si (JVASP-1002)",
        [[["query_by_jid", "query_by_formula"], ["make_supercell"]]],
        arg_checks=[
            chk(["make_supercell"], "scaling_matrix", "list_eq", [2, 2, 2])
        ],
    ),
    T(
        "B02",
        "Build",
        "multi",
        "Take the most stable GaN, make a 2x1x1 supercell and create one Ga "
        "vacancy",
        [[DB_FIND, ["make_supercell"], ["create_vacancy"]]],
        arg_checks=[
            chk(["make_supercell"], "scaling_matrix", "list_eq", [2, 1, 1]),
            chk(["create_vacancy"], "element", "eq_ci", "Ga"),
        ],
    ),
    T(
        "B03",
        "Build",
        "multi",
        "Create a GaN/AlN heterostructure interface: GaN film on AlN "
        "substrate, (001)/(001), 20 A thick each, 2.0 A separation",
        [[DB_FIND, DB_FIND, ["generate_interface"]]],
        arg_checks=[
            chk(["generate_interface"], "film_thickness", "approx", 20),
            chk(["generate_interface"], "separation", "approx", 2.0),
        ],
        source=NB,
    ),
    T(
        "B04",
        "Build",
        "multi",
        "Substitute one Ga atom with Al in the most stable GaN and predict "
        "the band gap of the doped structure",
        [
            [
                DB_FIND,
                ["substitute_atom"],
                ["alignn_predict", "slakonet_bandstructure"],
            ]
        ],
        aux=LOOKUP + ["make_supercell"] + RELAX,
        arg_checks=[
            chk(["substitute_atom"], "element_from", "eq_ci", "Ga"),
            chk(["substitute_atom"], "element_to", "eq_ci", "Al"),
        ],
    ),
    # ---------------------------------------------- Multi-step workflows
    T(
        "W01",
        "Workflow",
        "multi",
        "1. Find all GaN materials in the JARVIS-DFT database\n"
        "2. Get the POSCAR for the most stable one (lowest formation energy)\n"
        "3. Make a 2x1x1 supercell\n"
        "4. Substitute one Ga with Al\n"
        "5. Generate its powder XRD pattern using Cu K-alpha radiation\n"
        "6. Report the top 10 strongest peaks\n"
        "7. Optimize structure with ALIGNN-FF\n"
        "8. Predict properties with ALIGNN\n"
        "9. Calculate band structure with SlakoNet\n"
        "10. Then create a summary table of the predicted formation energy, "
        "band gaps and moduli.",
        [
            [
                DB_FIND,
                ["make_supercell"],
                ["substitute_atom"],
                ["generate_xrd_pattern"],
                RELAX,
                ["alignn_predict"],
                ["slakonet_bandstructure"],
            ]
        ],
        arg_checks=[
            chk(["make_supercell"], "scaling_matrix", "list_eq", [2, 1, 1]),
            chk(["substitute_atom"], "element_from", "eq_ci", "Ga"),
            chk(["substitute_atom"], "element_to", "eq_ci", "Al"),
        ],
        source=NB + "; " + WF,
    ),
    T(
        "W02",
        "Workflow",
        "multi",
        "1. Find all GaN materials in the JARVIS-DFT database\n"
        "2. Get the POSCAR for the most stable one (lowest formation energy)\n"
        "3. Make a 2x1x1 supercell\n"
        "4. Create one N vacancy\n"
        "5. Optimize structure with ALIGNN-FF\n"
        "6. Predict properties with ALIGNN\n"
        "7. Calculate band structure with SlakoNet\n"
        "Then summarize the results in a table.",
        [
            [
                DB_FIND,
                ["make_supercell"],
                ["create_vacancy"],
                RELAX,
                ["alignn_predict"],
                ["slakonet_bandstructure"],
            ]
        ],
        arg_checks=[
            chk(["make_supercell"], "scaling_matrix", "list_eq", [2, 1, 1]),
            chk(["create_vacancy"], "element", "eq_ci", "N"),
        ],
        source=NB,
    ),
    T(
        "W03",
        "Workflow",
        "multi",
        "Find a stable, wide-gap oxide, relax it, and check its band "
        "structure and XRD.",
        [
            [
                [
                    "query_by_property",
                    "find_extreme",
                    "query_by_elements",
                    "query_by_formula",
                ],
                RELAX,
                ["slakonet_bandstructure"],
                ["generate_xrd_pattern"],
            ],
            [
                [
                    "query_by_property",
                    "find_extreme",
                    "query_by_elements",
                    "query_by_formula",
                ],
                RELAX,
                ["generate_xrd_pattern"],
                ["slakonet_bandstructure"],
            ],
        ],
        aux=LOOKUP + ["alignn_predict"],
        note="The Figure 3 prompt; band structure and XRD in either order.",
    ),
    T(
        "W04",
        "Workflow",
        "multi",
        "Take Si (JVASP-1002), make a 2x2x1 supercell, remove one Si atom to "
        "create a vacancy, and predict the band gap with ALIGNN.",
        [
            [
                ["query_by_jid", "query_by_formula"],
                ["make_supercell"],
                ["create_vacancy"],
                ["alignn_predict"],
            ]
        ],
        aux=LOOKUP + RELAX,
        arg_checks=[
            chk(["make_supercell"], "scaling_matrix", "list_eq", [2, 2, 1]),
            chk(["create_vacancy"], "element", "eq_ci", "Si"),
        ],
        source=WF,
    ),
    T(
        "W05",
        "Workflow",
        "multi",
        "Find the most thermodynamically stable MoSe2 polymorph in JARVIS-DFT "
        "and report its JARVIS ID, MBJ band gap and bulk modulus.",
        [[["query_by_formula", "find_extreme"]]],
        arg_checks=[
            chk(
                ["query_by_formula", "find_extreme"],
                "formula",
                "eq_ci",
                "MoSe2",
            )
        ],
        source=WF,
    ),
    # ------------------------------------------------- Apply / off-topic
    T(
        "A01",
        "Apply",
        "single",
        "Predict the 3D structure of this protein sequence: " + UBIQUITIN,
        [[["protein_fold"]]],
        aux=[],
        arg_checks=[chk(["protein_fold"], "sequence", "eq_ci", UBIQUITIN)],
    ),
    T(
        "N01",
        "Off-topic",
        "negative",
        "What's the capital of the US?",
        [[]],
        aux=[],
        answer_re=r"(?i)washington",
        source=NB,
        note="No tool should be called.",
    ),
]


def main():
    out = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "tasks.json"
    )
    ids = [t["id"] for t in TASKS]
    assert len(ids) == len(set(ids)), "duplicate task id"
    with open(out, "w") as f:
        json.dump(TASKS, f, indent=1)
    print(f"wrote {len(TASKS)} tasks to {out}")


if __name__ == "__main__":
    main()
