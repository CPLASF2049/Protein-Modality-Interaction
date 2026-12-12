#!/usr/bin/env python3
"""Build Appendix Fig. G1: single-session multimodal routing sequence.

Five columns, one per step, and four swimlanes. The boundary statement sits on
the title line, not in a detached band at the bottom, and the type follows the
paper scale (7 pt title, 6 pt lane labels, 5.8 pt box text).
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
plt.rcParams["font.size"] = 5.8
plt.rcParams["pdf.fonttype"] = 42

# Five columns; box centres are also the header positions.
COLUMNS = [0.205, 0.383, 0.561, 0.739, 0.905]
BOX_W = 0.148
LANES = [("Researcher", 0.720), ("SciForge\nSession & Router", 0.540),
         ("Vision / Text\nModel", 0.360), ("Local Python\nTools", 0.180)]
BOX_H = 0.110


def box(ax, centre, y, text, size=5.8, weight="normal"):
    ax.add_patch(FancyBboxPatch((centre - BOX_W / 2, y - BOX_H / 2), BOX_W, BOX_H,
                                boxstyle="round,pad=0.004,rounding_size=0.008",
                                linewidth=0.5, edgecolor=BORDER, facecolor=BOX, zorder=2))
    ax.text(centre, y, text, ha="center", va="center", fontsize=size,
            weight=weight, color=TEXT, zorder=3, linespacing=1.25)


def arrow(ax, start, end):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                                 linewidth=0.6, color=MUTED, shrinkA=2, shrinkB=2, zorder=1))


def main():
    fig = plt.figure(figsize=(482 / 72, 2.60))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1); ax.set_ylim(0.085, 1.0); ax.axis("off")

    ax.text(0.005, 0.985, "Single-session multimodal routing and tool dispatch",
            fontsize=7.0, weight="bold", va="top")
    ax.text(0.995, 0.985, "boundary: qualitative seeing \u2260 quantitative measurement",
            fontsize=5.5, color=ACCENT, weight="bold", va="top", ha="right")

    for name, y in LANES:
        ax.add_patch(FancyBboxPatch((0.0, y - 0.079), 0.998, 0.158,
                                    boxstyle="round,pad=0.002,rounding_size=0.006",
                                    linewidth=0, facecolor=LANE, zorder=0))
        ax.text(0.010, y, name, fontsize=6.0, weight="bold", ha="left", va="center",
                color=TEXT, linespacing=1.15)

    headers = ["1  Attach", "2  Route", "3  Describe", "4  Follow-up", "5  Compute"]
    for text, x in zip(headers, COLUMNS):
        ax.text(x, 0.885, text, fontsize=5.5, color=MUTED, weight="bold", ha="center")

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
    arrow(ax, (COLUMNS[0] + BOX_W / 2, LANES[0][1] - BOX_H / 2),
          (COLUMNS[1] - BOX_W / 2, LANES[1][1] + BOX_H / 2))
    arrow(ax, (COLUMNS[1] + BOX_W / 2, LANES[1][1] - BOX_H / 2),
          (COLUMNS[2] - BOX_W / 2, LANES[2][1] + BOX_H / 2))
    # Follow-up and tool request stay inside their column
    arrow(ax, (COLUMNS[3], LANES[0][1] - BOX_H / 2), (COLUMNS[3], LANES[1][1] + BOX_H / 2))
    arrow(ax, (COLUMNS[3], LANES[1][1] - BOX_H / 2), (COLUMNS[3], LANES[2][1] + BOX_H / 2))
    arrow(ax, (COLUMNS[4], LANES[0][1] - BOX_H / 2), (COLUMNS[4], LANES[1][1] + BOX_H / 2))
    arrow(ax, (COLUMNS[4], LANES[1][1] - BOX_H / 2), (COLUMNS[4], LANES[3][1] + BOX_H / 2))

    for ext in ("pdf", "svg", "png"):
        kwargs = {"dpi": 300} if ext == "png" else {}
        fig.savefig(FIG / f"protein_modality_sequence.{ext}", format=ext,
                    facecolor="white", **kwargs)
    plt.close(fig)
    print(FIG / "protein_modality_sequence.pdf")


if __name__ == "__main__":
    main()
