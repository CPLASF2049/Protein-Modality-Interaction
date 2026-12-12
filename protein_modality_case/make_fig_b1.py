#!/usr/bin/env python3
"""Build Appendix Fig. G1: single-session multimodal routing sequence.

Five columns, one per step, and four swimlanes. Text sizes follow the paper
scale (7 pt titles, 5.5 pt lane labels, 5 pt body) and every box label is short
enough to stay inside its box at 482 pt.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"

TEXT = "#111111"
MUTED = "#4B5563"
ACCENT = "#B3400F"
LANE = "#F6F8FB"
BORDER = "#9AA3B2"
BOX = "#FFFFFF"

if any(f.name == "Arial" for f in font_manager.fontManager.ttflist):
    plt.rcParams["font.family"] = "Arial"
else:
    plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 5.5
plt.rcParams["pdf.fonttype"] = 42

# Five columns; box centres are also the header positions.
COLUMNS = [0.210, 0.388, 0.566, 0.744, 0.912]
BOX_W = 0.150
LANES = [("Researcher", 0.775), ("SciForge\nSession & Router", 0.585),
         ("Vision / Text\nModel", 0.395), ("Local Python\nTools", 0.205)]
BOX_H = 0.105


def box(ax, centre, y, text, size=5.0, weight="normal"):
    ax.add_patch(FancyBboxPatch((centre - BOX_W / 2, y - BOX_H / 2), BOX_W, BOX_H,
                                boxstyle="round,pad=0.004,rounding_size=0.008",
                                linewidth=0.5, edgecolor=BORDER, facecolor=BOX, zorder=2))
    ax.text(centre, y, text, ha="center", va="center", fontsize=size,
            weight=weight, color=TEXT, zorder=3, linespacing=1.25)


def arrow(ax, start, end):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                                 linewidth=0.6, color=MUTED, shrinkA=2, shrinkB=2, zorder=1))


def main():
    fig = plt.figure(figsize=(482 / 72, 3.05))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax.text(0.005, 0.985, "Single-session multimodal routing and tool dispatch",
            fontsize=7.0, weight="bold", va="top")

    for name, y in LANES:
        ax.add_patch(FancyBboxPatch((0.0, y - 0.0775), 0.998, 0.155,
                                    boxstyle="round,pad=0.002,rounding_size=0.006",
                                    linewidth=0, facecolor=LANE, zorder=0))
        ax.text(0.012, y, name, fontsize=5.5, weight="bold", ha="left", va="center",
                color=TEXT, linespacing=1.15)

    headers = ["1  Attach", "2  Route", "3  Describe", "4  Follow-up", "5  Compute"]
    for text, x in zip(headers, COLUMNS):
        ax.text(x, 0.905, text, fontsize=5.0, color=MUTED, weight="bold", ha="center")

    # Researcher
    box(ax, COLUMNS[0], LANES[0][1], "upload\nstructure-overview.png")
    box(ax, COLUMNS[3], LANES[0][1], "\u201cother than Lys8?\u201d")
    box(ax, COLUMNS[4], LANES[0][1], "request exact RMSD")

    # Session and router
    box(ax, COLUMNS[1], LANES[1][1], "visionMode: native\nkeep image context")
    box(ax, COLUMNS[3], LANES[1][1], "route follow-up\nsame thread")
    box(ax, COLUMNS[4], LANES[1][1], "dispatch tool\nno vision estimate")

    # Model
    box(ax, COLUMNS[2], LANES[2][1], "fold + colour description\nlabelled residues")
    box(ax, COLUMNS[3], LANES[2][1], "return Pro12")

    # Tools
    box(ax, COLUMNS[4], LANES[3][1], "Kabsch SVD + Horn\n0.734 \u00c5 C\u03b1 / 0.7651 \u00c5")

    # Attach -> route -> describe
    arrow(ax, (COLUMNS[0] + 0.035, LANES[0][1] - BOX_H / 2), (COLUMNS[1] - 0.02, LANES[1][1] + BOX_H / 2))
    arrow(ax, (COLUMNS[1] + 0.035, LANES[1][1] - BOX_H / 2), (COLUMNS[2] - 0.02, LANES[2][1] + BOX_H / 2))
    # Follow-up and tool request stay inside their column
    arrow(ax, (COLUMNS[3], LANES[0][1] - BOX_H / 2), (COLUMNS[3], LANES[1][1] + BOX_H / 2))
    arrow(ax, (COLUMNS[3], LANES[1][1] - BOX_H / 2), (COLUMNS[3], LANES[2][1] + BOX_H / 2))
    arrow(ax, (COLUMNS[4], LANES[0][1] - BOX_H / 2), (COLUMNS[4], LANES[1][1] + BOX_H / 2))
    arrow(ax, (COLUMNS[4], LANES[1][1] - BOX_H / 2), (COLUMNS[4], LANES[3][1] + BOX_H / 2))

    # Guardrail band under the swimlanes
    ax.add_patch(FancyBboxPatch((0.30, 0.015), 0.52, 0.065,
                                boxstyle="round,pad=0.004,rounding_size=0.008",
                                linewidth=0.5, edgecolor=ACCENT, facecolor="#FBF3EF", zorder=2))
    ax.text(0.56, 0.0475, "boundary: qualitative seeing \u2260 quantitative measurement",
            fontsize=5.0, color=ACCENT, weight="bold", ha="center", va="center")

    for ext in ("pdf", "svg", "png"):
        kwargs = {"dpi": 300} if ext == "png" else {}
        fig.savefig(FIG / f"protein_modality_sequence.{ext}", format=ext,
                    facecolor="white", **kwargs)
    plt.close(fig)
    print(FIG / "protein_modality_sequence.pdf")


if __name__ == "__main__":
    main()
