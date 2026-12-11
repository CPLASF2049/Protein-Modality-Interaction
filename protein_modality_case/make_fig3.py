#!/usr/bin/env python3
"""Build Fig. 3: router architecture and the protein case, 482 pt wide."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"

# Journal-like palette: black text, low-saturation fills, one accent.
TEXT = "#111111"
MUTED = "#4B5563"
ACCENT = "#B3400F"
INPUT = "#E8EEF5"
TEXT_BG = "#E6EEF7"
VISION_BG = "#EEEAF5"
TOOL_BG = "#E8F1E8"
OUT_BG = "#F4F1EA"
BORDER = "#8A94A6"

if any(f.name.lower() == "arial.ttf" for f in font_manager.fontManager.ttflist):
    plt.rcParams["font.family"] = "Arial"
else:
    plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 6.4
plt.rcParams["text.color"] = TEXT
plt.rcParams["axes.edgecolor"] = BORDER
plt.rcParams["pdf.fonttype"] = 42


def box(ax, x, y, w, h, label, face, size=6.2, weight="normal", pad=0.006):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad={pad},rounding_size=0.012",
        linewidth=0.55, edgecolor=BORDER, facecolor=face, zorder=2,
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
            fontsize=size, color=TEXT, weight=weight, zorder=3, linespacing=1.25)
    return patch


def arrow(ax, start, end, color=MUTED, width=0.7, style="-|>", rad=0.0):
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle=style, mutation_scale=7,
        linewidth=width, color=color, shrinkA=1.2, shrinkB=1.2,
        connectionstyle=f"arc3,rad={rad}", zorder=1,
    ))


def panel_a(ax):
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.0, 0.98, "a", fontsize=8.2, weight="bold", va="top")
    ax.text(0.045, 0.98, "One router, three scientific routes", fontsize=7.0, weight="bold", va="top")

    # Inputs
    ax.text(0.02, 0.86, "Heterogeneous inputs", fontsize=5.9, color=MUTED, weight="bold")
    input_labels = [
        ("Text & protocols", 0.76),
        ("Figures & rendered views", 0.55),
        ("Structured data & coordinates", 0.30),
    ]
    for label, y in input_labels:
        box(ax, 0.02, y, 0.20, 0.13, label, INPUT, 5.9)
        arrow(ax, (0.225, y + 0.065), (0.285, y + 0.065))

    # Router
    box(ax, 0.285, 0.14, 0.43, 0.72, "", "#FFFFFF", pad=0.004)
    ax.text(0.50, 0.815, "SciForge Model Router\n& Tool Dispatch", ha="center", va="center",
            fontsize=6.6, weight="bold", linespacing=1.25)
    box(ax, 0.305, 0.61, 0.39, 0.13, "Text Route\nscientific context + evidence boundaries", TEXT_BG, 5.8)
    box(ax, 0.305, 0.405, 0.39, 0.15,
        "Vision Route\nvisionMode: native; translator fallback for text-only models",
        VISION_BG, 5.8)
    box(ax, 0.305, 0.20, 0.39, 0.14,
        "Deterministic Tool Route\nlocal geometry, rendering, sequence tools",
        TOOL_BG, 5.8)

    # Guardrail
    ax.text(0.50, 0.165, "Guardrail: qualitative seeing  ≠  quantitative measurement",
            ha="center", va="center", fontsize=5.7, color=ACCENT, weight="bold")
    ax.text(0.50, 0.145, "vision never estimates exact values from pixels",
            ha="center", va="center", fontsize=5.2, color=ACCENT)

    # Outputs
    box(ax, 0.76, 0.38, 0.22, 0.38,
        "Fused answer\nin one session\n\nvisual description\n+ exact values\n+ evidence boundaries",
        OUT_BG, 5.7)
    for y in (0.675, 0.48, 0.27):
        arrow(ax, (0.715, y), (0.755, 0.57), rad=0.0 if y == 0.48 else 0.08)
    ax.text(0.87, 0.30, "traceable record", ha="center", va="center", fontsize=5.4, color=MUTED)
    ax.text(0.87, 0.79, "same local session", ha="center", va="center", fontsize=5.4, color=MUTED)


def image_ax(ax, image_path, bounds, title=None):
    inset = ax.inset_axes(bounds)
    img = Image.open(image_path)
    inset.imshow(img)
    inset.set_xticks([]); inset.set_yticks([])
    for spine in inset.spines.values():
        spine.set_linewidth(0.4); spine.set_color(BORDER)
    if title:
        inset.set_title(title, fontsize=5.7, pad=2.5, loc="left")


def panel_b(ax):
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.0, 0.98, "b", fontsize=8.2, weight="bold", va="top")
    ax.text(0.045, 0.98, "Visual interaction in one local session", fontsize=7.0, weight="bold", va="top")
    image_ax(ax, FIG / "structure-overview.png", [0.02, 0.28, 0.43, 0.62])
    ax.text(0.02, 0.24, "1L2Y Cα trace, N→C color, labeled residues", fontsize=5.3, color=MUTED)

    box(ax, 0.49, 0.00, 0.50, 0.90, "", "#FBFCFE", pad=0.004)
    ax.text(0.50, 0.865, "local SciForge session", fontsize=5.8, weight="bold")
    steps = [
        ("1  Upload", "structure-overview.png"),
        ("2  Describe", "Trp-cage fold + N→C color"),
        ("3  Follow-up", "“other than Lys8” → Pro12"),
        ("4  Tool", "Kabsch RMSD in same thread"),
    ]
    for i, (head, body) in enumerate(steps):
        y = 0.70 - i * 0.165
        ax.text(0.505, y, head, fontsize=5.5, weight="bold")
        ax.text(0.505, y - 0.055, body, fontsize=5.3, color=MUTED)
        if i < 3:
            arrow(ax, (0.735, y - 0.075), (0.735, y - 0.145), color="#9AA3B2", width=0.5)


def panel_c(ax):
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.0, 0.98, "c", fontsize=8.2, weight="bold", va="top")
    ax.text(0.045, 0.98, "Native vs design, verified by local tools", fontsize=7.0, weight="bold", va="top")
    image_ax(ax, FIG / "design-comparison.png", [0.02, 0.22, 0.56, 0.68])
    ax.text(0.02, 0.18, "grey: native 1L2Y   |   blue: mpnn_8   |   right: native Cα contacts",
            fontsize=4.9, color=MUTED)

    box(ax, 0.60, 0.10, 0.39, 0.78, "", "#FBFCFE", pad=0.004)
    ax.text(0.615, 0.835, "tool-anchored metrics", fontsize=5.7, weight="bold")
    rows = [
        ("Cα RMSD", "0.73 Å (0.734 Å)"),
        ("All-backbone", "0.7651 Å"),
        ("Mean pLDDT", "0.9155"),
        ("Native contacts", "70 (8 Å, |i-j|≥1)"),
    ]
    rows.append(("Native control", "0.5115 Å / 0.9115"))
    for i, (label, value) in enumerate(rows):
        y = 0.72 - i * 0.125
        ax.text(0.615, y, label, fontsize=5.3, color=MUTED)
        ax.text(0.945, y, value, fontsize=5.8, weight="bold", ha="right")
    ax.text(0.615, 0.145, "SVD / Horn agree to 1e-4", fontsize=5.0, color=MUTED)
    ax.text(0.615, 0.075, "Computational comparison only;\ndoes not establish experimental stability.",
            fontsize=5.1, color=ACCENT, weight="bold", linespacing=1.15)


def main():
    width_pt = 482.0
    fig = plt.figure(figsize=(width_pt / 72.0, 6.15))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1.0], hspace=0.10, wspace=0.05)
    ax_a = fig.add_subplot(gs[0, :])
    ax_b = fig.add_subplot(gs[1, 0])
    ax_c = fig.add_subplot(gs[1, 1])
    panel_a(ax_a); panel_b(ax_b); panel_c(ax_c)
    fig.subplots_adjust(left=0.008, right=0.992, top=0.985, bottom=0.015)

    for ext in ("pdf", "svg", "png"):
        kwargs = {"dpi": 300} if ext == "png" else {}
        fig.savefig(FIG / f"fig3_scientific_modalities.{ext}", format=ext,
                    facecolor="white", **kwargs)
    plt.close(fig)
    print(FIG / "fig3_scientific_modalities.pdf")


if __name__ == "__main__":
    main()
