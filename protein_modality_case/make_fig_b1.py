#!/usr/bin/env python3
"""Build Appendix Fig. B1: single-session multimodal routing sequence."""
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

if any(f.name.lower() == "arial.ttf" for f in font_manager.fontManager.ttflist):
    plt.rcParams["font.family"] = "Arial"
else:
    plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 5.6
plt.rcParams["pdf.fonttype"] = 42


def box(ax, x, y, w, h, text, size=5.2, weight="normal", edge=BORDER, face=BOX):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
        boxstyle="round,pad=0.004,rounding_size=0.008",
        linewidth=0.5, edgecolor=edge, facecolor=face, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=size, weight=weight, color=TEXT, zorder=3, linespacing=1.2)


def arrow(ax, start, end, color=MUTED, width=0.55):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
        linewidth=width, color=color, shrinkA=2, shrinkB=2, zorder=1))


def main():
    fig = plt.figure(figsize=(482 / 72, 3.85))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax.text(0.005, 0.985, "b", fontsize=8.2, weight="bold", va="top")
    ax.text(0.04, 0.985, "Single-session multimodal routing and tool dispatch", fontsize=6.9, weight="bold", va="top")

    lanes = [
        ("Researcher", 0.76),
        ("SciForge\nSession & Router", 0.56),
        ("Vision / Text\nModel", 0.36),
        ("Local Python\nTools", 0.16),
    ]
    for name, y in lanes:
        ax.add_patch(FancyBboxPatch((0.0, y - 0.015), 0.995, 0.145,
            boxstyle="round,pad=0.002,rounding_size=0.006",
            linewidth=0, facecolor=LANE, zorder=0))
        ax.text(0.015, y + 0.057, name, fontsize=5.2, weight="bold",
                ha="left", va="center", color=TEXT, linespacing=1.1)

    # Column headers
    headers = [
        ("1  Attach", 0.16),
        ("2  Route", 0.35),
        ("3  Describe", 0.54),
        ("4  Follow-up", 0.73),
        ("5  Compute", 0.91),
    ]
    for text, x in headers:
        ax.text(x, 0.945, text, fontsize=5.2, color=MUTED, weight="bold", ha="center")

    # Step boxes
    box(ax, 0.14, 0.77, 0.13, 0.075, "upload structure-overview.png", 4.9)
    box(ax, 0.30, 0.57, 0.13, 0.085, "visionMode: native\nkeep image context", 4.8)
    box(ax, 0.47, 0.37, 0.13, 0.085, "fold + color description\nlabeled residues", 4.8)
    box(ax, 0.64, 0.77, 0.13, 0.075, "“other than Lys8?”", 4.9)
    box(ax, 0.64, 0.57, 0.13, 0.075, "route follow-up\nsame thread", 4.8)
    box(ax, 0.81, 0.37, 0.13, 0.075, "return Pro12", 4.9)
    box(ax, 0.81, 0.77, 0.13, 0.075, "request exact RMSD", 4.9)
    box(ax, 0.81, 0.57, 0.13, 0.085, "dispatch tool\nno vision estimate", 4.8)
    box(ax, 0.81, 0.17, 0.15, 0.085, "Kabsch SVD + Horn\n0.734 Å Cα / 0.7651 Å", 4.6)

    # Arrows: attach -> route -> vision
    arrow(ax, (0.27, 0.807), (0.30, 0.64))
    arrow(ax, (0.43, 0.61), (0.47, 0.44))
    # follow-up
    arrow(ax, (0.77, 0.807), (0.77, 0.66))
    arrow(ax, (0.77, 0.59), (0.81, 0.42))
    # tool request
    arrow(ax, (0.94, 0.807), (0.94, 0.67))
    arrow(ax, (0.88, 0.57), (0.88, 0.26))

    # Guardrail
    ax.add_patch(FancyBboxPatch((0.30, 0.035), 0.52, 0.055,
        boxstyle="round,pad=0.004,rounding_size=0.008",
        linewidth=0.5, edgecolor=ACCENT, facecolor="#FBF3EF", zorder=2))
    ax.text(0.56, 0.062, "boundary: qualitative seeing ≠ quantitative measurement",
            fontsize=5.0, color=ACCENT, weight="bold", ha="center", va="center")
    ax.text(0.56, 0.012, "the vision route never estimates exact values from pixels",
            fontsize=4.6, color=ACCENT, ha="center", va="center")

    for ext in ("pdf", "svg", "png"):
        kwargs = {"dpi": 300} if ext == "png" else {}
        fig.savefig(FIG / f"protein_modality_sequence.{ext}", format=ext,
                    facecolor="white", **kwargs)
    plt.close(fig)
    print(FIG / "protein_modality_sequence.pdf")


if __name__ == "__main__":
    main()
