#!/usr/bin/env python3
"""Schematic figures for the AtomGPT.org Super App Store Perspective.
Capability/vision-focused, no source code shown."""
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import (  # noqa: E402
    FancyBboxPatch,
    FancyArrowPatch,
    Circle,
)
from matplotlib.patches import Wedge, Rectangle  # noqa: E402
import matplotlib.font_manager as fm  # noqa: E402

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.linewidth": 0.8,
    }
)

# ---- palette -------------------------------------------------------------
INK = "#1b2430"
MUTE = "#5b6672"
CATS = {
    # visible app cards in the public catalogue (135, live 15 Dec 2026)
    "Explore": ("#2f6fb3", 40),  # blue
    "Build": ("#2e9e8f", 18),  # teal
    "Predict": ("#7a55b5", 39),  # purple
    "Characterize": ("#c8863a", 13),  # amber
    "Apply": ("#c0504d", 21),  # red
    "Validate": ("#5a7d3a", 4),  # green
}
# MCP-listed operations per category tool (294, live 15 Dec 2026)
MCP_OPS = {
    "Explore": 72,
    "Build": 51,
    "Predict": 87,
    "Characterize": 36,
    "Apply": 45,
    "Validate": 3,
}


def rbox(
    ax,
    x,
    y,
    w,
    h,
    fc,
    ec,
    text,
    fs=9,
    tc=INK,
    weight="normal",
    align="center",
    pad=0.02,
    rounding=0.02,
    lw=1.0,
    alpha=1.0,
):
    b = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad={pad},rounding_size={rounding}",
        linewidth=lw,
        edgecolor=ec,
        facecolor=fc,
        alpha=alpha,
        mutation_aspect=1,
    )
    ax.add_patch(b)
    if text:
        ha = {"center": "center", "left": "left"}[align]
        tx = x + w / 2 if align == "center" else x + 0.12
        ax.text(
            tx,
            y + h / 2,
            text,
            ha=ha,
            va="center",
            fontsize=fs,
            color=tc,
            weight=weight,
            zorder=5,
        )
    return b


# =========================================================================
# FIGURE 1: Layered platform architecture
# =========================================================================
def figure1():
    fig, ax = plt.subplots(figsize=(11.2, 6.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.6)
    ax.axis("off")

    # ---- Layer 4: users / clients (top) --------------------------------
    ax.text(
        6,
        6.35,
        "Scientists  ·  Students  ·  Autonomous agents",
        ha="center",
        fontsize=10.5,
        weight="bold",
        color=INK,
    )
    clients = [
        "Web / mobile UI",
        "Claude",
        "ChatGPT",
        "Cursor",
        "Python / REST",
    ]
    cw = 2.05
    gap = 0.15
    total = len(clients) * cw + (len(clients) - 1) * gap
    x0 = 6 - total / 2
    for i, c in enumerate(clients):
        rbox(
            ax, x0 + i * (cw + gap), 5.55, cw, 0.5, "#eef2f6", MUTE, c, fs=8.7
        )

    # arrows clients <-> agentic layer
    for i in range(len(clients)):
        cx = x0 + i * (cw + gap) + cw / 2
        ax.add_patch(
            FancyArrowPatch(
                (cx, 5.53),
                (cx, 5.18),
                arrowstyle="<->",
                mutation_scale=9,
                lw=1.0,
                color=MUTE,
            )
        )

    # ---- Layer 3: AGAPI agentic orchestration --------------------------
    rbox(ax, 0.6, 4.45, 10.8, 0.72, "#1b2430", "#1b2430", "", lw=0)
    ax.text(
        1.05,
        4.98,
        "AGAPI: agentic tool-calling layer",
        ha="left",
        fontsize=11,
        weight="bold",
        color="white",
    )
    ax.text(
        1.05,
        4.66,
        "MCP (6 category tools)  ·  OpenAPI  ·  Apache-2.0",
        ha="left",
        fontsize=8.6,
        color="#c7d2dd",
    )
    for i, stage in enumerate(["Plan", "Call tool", "Observe", "Report"]):
        sx = 6.55 + i * 1.20
        rbox(
            ax,
            sx,
            4.55,
            1.08,
            0.52,
            "#2f6fb3",
            "#2f6fb3",
            stage,
            fs=8.4,
            tc="white",
            weight="bold",
        )
        if i < 3:
            ax.add_patch(
                FancyArrowPatch(
                    (sx + 1.08, 4.81),
                    (sx + 1.20, 4.81),
                    arrowstyle="-|>",
                    mutation_scale=8,
                    lw=1.1,
                    color="white",
                )
            )

    ax.add_patch(
        FancyArrowPatch(
            (6, 4.43),
            (6, 4.06),
            arrowstyle="<->",
            mutation_scale=11,
            lw=1.4,
            color=INK,
        )
    )
    ax.text(
        6.15,
        4.24,
        "294 MCP-listed endpoint operations",
        ha="left",
        fontsize=7.8,
        color=MUTE,
        style="italic",
    )

    # ---- Layer 2: the app store (6 categories) -------------------------
    ax.text(
        6,
        3.82,
        "The Super App Store: 135 app cards in 6 stages"
        " of discovery (hosted service)",
        ha="center",
        fontsize=10.5,
        weight="bold",
        color=INK,
    )
    reps = {
        "Explore": "JARVIS-DFT · PDB · OPTIMADE\nperiodic table · literature",
        "Build": "heterostructures · MOFs\ngrain boundaries · alloys (SQS)",
        "Predict": "ALIGNN · force fields · NEB\ntight-binding · quantum",
        "Characterize": "XRD · Raman · STEM\nneutron · SAXS · thermal",
        "Apply": "batteries · solar · catalysis\nsuperconductors · H₂ storage",
        "Validate": "reference & hallucination\ncheckers · AI-text detector",
    }
    cw2 = 1.83
    gap2 = 0.10
    total2 = 6 * cw2 + 5 * gap2
    x0 = 6 - total2 / 2
    for i, (name, (col, n)) in enumerate(CATS.items()):
        x = x0 + i * (cw2 + gap2)
        rbox(ax, x, 2.30, cw2, 1.28, col, col, "", rounding=0.03)
        ax.text(
            x + cw2 / 2,
            3.40,
            name,
            ha="center",
            fontsize=9.6,
            weight="bold",
            color="white",
        )
        ax.text(
            x + cw2 / 2,
            3.14,
            f"{n} apps · {MCP_OPS[name]} ops",
            ha="center",
            fontsize=8.0,
            color="white",
        )
        ax.text(
            x + cw2 / 2,
            2.66,
            reps[name],
            ha="center",
            fontsize=5.9,
            color="white",
            linespacing=1.25,
        )

    ax.add_patch(
        FancyArrowPatch(
            (6, 2.24),
            (6, 1.92),
            arrowstyle="<->",
            mutation_scale=11,
            lw=1.4,
            color=INK,
        )
    )

    # ---- Layer 1: open foundations -------------------------------------
    rbox(ax, 0.6, 0.35, 10.8, 1.42, "#f3f1ea", "#d8d2c2", "", rounding=0.02)
    ax.text(
        6,
        1.55,
        "Foundations  (open packages & open-weight"
        " models; self-hosted inference)",
        ha="center",
        fontsize=10.2,
        weight="bold",
        color=INK,
    )
    found = [
        ("Databases", "JARVIS-DFT (~100k) · JARVIS-FF\nCOD · OPTIMADE · PDB"),
        (
            "Materials AI models",
            "AtomGPT · ALIGNN · ALIGNN-FF\nSlaKoNet · DiffractGPT · ESMFold",
        ),
        (
            "Open-source LLMs",
            "gpt-oss-20b · Mistral (LoRAs)\nGemma · Qwen2-VL · SAM",
        ),
        (
            "Simulation kernels",
            "jarvis-tools · spglib · phonopy\ntight-binding · MD · MC",
        ),
    ]
    fw = 2.52
    fgap = 0.13
    ftot = 4 * fw + 3 * fgap
    fx0 = 6 - ftot / 2
    for i, (t, d) in enumerate(found):
        x = fx0 + i * (fw + fgap)
        rbox(ax, x, 0.52, fw, 0.82, "white", "#c9c2b0", "", rounding=0.02)
        ax.text(
            x + fw / 2,
            1.16,
            t,
            ha="center",
            fontsize=8.4,
            weight="bold",
            color=INK,
        )
        ax.text(
            x + fw / 2,
            0.80,
            d,
            ha="center",
            fontsize=6.7,
            color=MUTE,
            linespacing=1.25,
        )

    ax.text(
        6,
        0.12,
        "atomgpt.org  ·  free hosted access (quota-limited)  · "
        " open packages at github.com/atomgptlab",
        ha="center",
        fontsize=8,
        color=MUTE,
        style="italic",
    )
    fig.savefig("FigArch.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# =========================================================================
# FIGURE 2: Closed discovery loop over the six categories
# =========================================================================
def figure2():
    fig, ax = plt.subplots(figsize=(6.6, 6.6))
    ax.set_xlim(-1.35, 1.35)
    ax.set_ylim(-1.45, 1.45)
    ax.axis("off")
    ax.set_aspect("equal")

    order = [
        "Explore",
        "Build",
        "Predict",
        "Characterize",
        "Apply",
        "Validate",
    ]
    n = len(order)
    R = 1.0
    ang = np.linspace(90, 90 - 360, n, endpoint=False)  # clockwise from top
    pos = {}
    for name, a in zip(order, ang):
        th = np.radians(a)
        pos[name] = (R * np.cos(th), R * np.sin(th))

    # curved arrows around the loop
    for i in range(n):
        a0 = np.radians(ang[i])
        a1 = np.radians(ang[(i + 1) % n])
        p0 = (0.72 * np.cos(a0), 0.72 * np.sin(a0))
        p1 = (0.72 * np.cos(a1), 0.72 * np.sin(a1))
        arr = FancyArrowPatch(
            p0,
            p1,
            connectionstyle="arc3,rad=-0.26",
            arrowstyle="-|>",
            mutation_scale=15,
            lw=2.0,
            color="#9aa4b0",
        )
        ax.add_patch(arr)

    verbs = {
        "Explore": "search data & literature",
        "Build": "generate structures",
        "Predict": "compute properties",
        "Characterize": "match to experiment",
        "Apply": "screen for devices",
        "Validate": "check & verify",
    }
    for name in order:
        x, y = pos[name]
        col, cnt = CATS[name]
        c = Circle(
            (x, y), 0.44, facecolor=col, edgecolor="white", lw=2, zorder=4
        )
        ax.add_patch(c)
        ax.text(
            x,
            y + 0.05,
            name,
            ha="center",
            va="center",
            color="white",
            fontsize=14,
            weight="bold",
            zorder=5,
        )
        ax.text(
            x,
            y - 0.17,
            f"{cnt}",
            ha="center",
            va="center",
            color="white",
            fontsize=12.5,
            zorder=5,
        )
        # outward caption
        rr = 1.50
        lx, ly = rr * np.cos(np.radians(ang[order.index(name)])), rr * np.sin(
            np.radians(ang[order.index(name)])
        )
        va = "bottom" if ly > 0.2 else ("top" if ly < -0.2 else "center")
        ha = "left" if lx > 0.2 else ("right" if lx < -0.2 else "center")
        ax.text(
            lx,
            ly,
            verbs[name],
            ha=ha,
            va=va,
            fontsize=13.5,
            color=MUTE,
            style="italic",
        )

    # center hub
    ax.add_patch(
        Circle((0, 0), 0.42, facecolor=INK, edgecolor="none", zorder=3)
    )
    ax.text(
        0,
        0.09,
        "AGAPI",
        ha="center",
        va="center",
        color="white",
        fontsize=17,
        weight="bold",
        zorder=4,
    )
    ax.text(
        0,
        -0.14,
        "agentic\nautonomy",
        ha="center",
        va="center",
        color="#c7d2dd",
        fontsize=11.5,
        zorder=4,
        linespacing=1.1,
    )
    # spokes hub->nodes
    for name in order:
        x, y = pos[name]
        ax.plot(
            [0.40 * x / R, 0.70 * x / R],
            [0.40 * y / R, 0.70 * y / R],
            color="#c7ccd3",
            lw=0.8,
            ls=(0, (2, 2)),
            zorder=1,
        )
    fig.savefig("FigLoop.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# =========================================================================
# FIGURE 3: Example agentic workflow trace
# =========================================================================
def figure3():
    fig, ax = plt.subplots(figsize=(7.4, 6.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")

    ax.text(0.2, 9.65, "User prompt", fontsize=8.5, color=MUTE, weight="bold")
    rbox(
        ax,
        0.2,
        9.0,
        9.6,
        0.55,
        "#eef2f6",
        MUTE,
        "“Find a stable, wide-gap oxide, relax it, and"
        " check its band structure and XRD.”",
        fs=8.8,
        align="center",
    )

    steps = [
        ("Plan", "LLM proposes the next tool call(s)", "#1b2430", "white"),
        (
            "Explore",
            "Query JARVIS-DFT for stable oxides,\ngap > 3"
            " eV, low energy-above-hull",
            CATS["Explore"][0],
            "white",
        ),
        (
            "Predict",
            "ALIGNN screens formation energy\n& band gap of candidates",
            CATS["Predict"][0],
            "white",
        ),
        (
            "Predict",
            "ALIGNN-FF relaxes the top structure\n(atoms + cell)",
            CATS["Predict"][0],
            "white",
        ),
        (
            "Predict",
            "SlaKoNet tight-binding band structure,\nDOS, and gap",
            CATS["Predict"][0],
            "white",
        ),
        (
            "Characterize",
            "Simulate the powder XRD pattern;\nDiffractGPT cross-check",
            CATS["Characterize"][0],
            "white",
        ),
        (
            "Validate",
            "Reference-checker verifies cited\nliterature values",
            CATS["Validate"][0],
            "white",
        ),
        (
            "Report",
            "Assemble structures, plots & tool outputs;\nflag"
            " ML-level uncertainty for escalation",
            "#1b2430",
            "white",
        ),
    ]
    y = 8.15
    h = 0.74
    dy = 0.98
    box_x = 2.1
    box_w = 7.25
    tag_x = 0.2
    tag_w = 1.7
    prev_cy = None
    for i, (tag, desc, col, tc) in enumerate(steps):
        cy = y - i * dy
        # tag chip
        rbox(
            ax,
            tag_x,
            cy,
            tag_w,
            h,
            col,
            col,
            tag,
            fs=8.6,
            tc=tc,
            weight="bold",
        )
        # description
        rbox(
            ax,
            box_x,
            cy,
            box_w,
            h,
            "white",
            "#cfd6de",
            desc,
            fs=8.4,
            align="center",
            tc=INK,
        )
        # connector
        if prev_cy is not None:
            ax.add_patch(
                FancyArrowPatch(
                    (tag_x + tag_w / 2, prev_cy),
                    (tag_x + tag_w / 2, cy + h),
                    arrowstyle="-|>",
                    mutation_scale=9,
                    lw=1.3,
                    color=MUTE,
                )
            )
        prev_cy = cy
    # arrow from prompt to first step
    ax.add_patch(
        FancyArrowPatch(
            (tag_x + tag_w / 2, 9.0),
            (tag_x + tag_w / 2, y + h),
            arrowstyle="-|>",
            mutation_scale=9,
            lw=1.3,
            color=MUTE,
        )
    )

    # side note bracket: single natural-language request -> autonomous chain
    ax.annotate(
        "",
        xy=(9.92, y + h),
        xytext=(9.92, y - 7 * dy),
        arrowprops=dict(arrowstyle="-", lw=1.0, color=MUTE),
    )
    ax.text(
        9.72,
        y - 3 * dy + 0.3,
        "one prompt → multi-tool autonomous chain",
        rotation=90,
        va="center",
        ha="center",
        fontsize=7.6,
        color=MUTE,
        style="italic",
    )
    fig.savefig(
        "FigWorkflow.png", dpi=300, bbox_inches="tight", facecolor="white"
    )
    plt.close(fig)


figure1()
figure2()
figure3()
print("wrote FigArch.png, FigLoop.png, FigWorkflow.png")
