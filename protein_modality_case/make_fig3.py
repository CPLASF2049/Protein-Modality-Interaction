#!/usr/bin/env python3
"""Build Fig. 3: router architecture, one local session, and the structural controls.

Panel c draws the three superposed C-alpha traces and the design-minus-native
distance map at their true point size instead of embedding a bitmap, so the
labels stay legible at 482 pt. Panel d carries the tool-anchored numbers.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image

from structure_panels import (CONTROL, DESIGN, NATIVE, draw_distance_diff,
                              draw_overlay, load_case)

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

if any(f.name == "Arial" for f in font_manager.fontManager.ttflist):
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


def heading(ax, letter, title):
    ax.text(0.0, 1.0, letter, fontsize=8.2, weight="bold", va="top", ha="left",
            transform=ax.transAxes)
    ax.text(0.045, 1.0, title, fontsize=7.0, weight="bold", va="top", ha="left",
            transform=ax.transAxes)


def panel_a(ax):
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    heading(ax, "a", "One router, three scientific routes")

    ax.text(0.02, 0.80, "Heterogeneous inputs", fontsize=5.8, color=MUTED, weight="bold")
    for label, y in (("Text & protocols", 0.60),
                     ("Figures & rendered views", 0.38),
                     ("Structured data & coordinates", 0.16)):
        box(ax, 0.02, y, 0.20, 0.16, label, INPUT, 5.8)
        arrow(ax, (0.225, y + 0.08), (0.283, y + 0.08))

    box(ax, 0.285, 0.02, 0.43, 0.88, "", "#FFFFFF", pad=0.004)
    ax.text(0.50, 0.845, "SciForge Model Router\n& Tool Dispatch", ha="center", va="center",
            fontsize=6.6, weight="bold", linespacing=1.25)
    box(ax, 0.305, 0.60, 0.39, 0.17, "Text Route\nscientific context + evidence boundaries",
        TEXT_BG, 5.7)
    box(ax, 0.305, 0.385, 0.39, 0.19,
        "Vision Route\nvisionMode: native; translator fallback for text-only models", VISION_BG, 5.7)
    box(ax, 0.305, 0.17, 0.39, 0.19,
        "Deterministic Tool Route\nlocal geometry, rendering, sequence tools", TOOL_BG, 5.7)

    ax.text(0.50, 0.125, "Guardrail: qualitative seeing  \u2260  quantitative measurement",
            ha="center", va="center", fontsize=5.5, color=ACCENT, weight="bold")
    ax.text(0.50, 0.07, "vision never estimates exact values from pixels",
            ha="center", va="center", fontsize=5.0, color=ACCENT)

    box(ax, 0.76, 0.16, 0.22, 0.60,
        "Fused answer\nin one session\n\nvisual description\n+ exact values\n+ evidence boundaries",
        OUT_BG, 5.5)
    for y in (0.655, 0.50, 0.26):
        arrow(ax, (0.715, y), (0.755, 0.46), rad=0.0 if y == 0.50 else 0.08)
    ax.text(0.87, 0.80, "same local session", ha="center", va="center", fontsize=5.2, color=MUTED)
    ax.text(0.87, 0.11, "traceable record", ha="center", va="center", fontsize=5.2, color=MUTED)


def image_ax(ax, image_path, bounds, title=None):
    inset = ax.inset_axes(bounds)
    inset.imshow(Image.open(image_path))
    inset.set_xticks([]); inset.set_yticks([])
    for spine in inset.spines.values():
        spine.set_linewidth(0.4); spine.set_color(BORDER)
    if title:
        inset.set_title(title, fontsize=5.7, pad=2.5, loc="left")


def panel_b(ax):
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    heading(ax, "b", "Visual interaction in one local session")
    image_ax(ax, FIG / "structure-overview.png", [0.02, 0.30, 0.43, 0.58])
    ax.text(0.02, 0.24, "1L2Y C\u03b1 trace, N\u2192C color, labeled residues",
            fontsize=5.2, color=MUTED)

    box(ax, 0.49, 0.02, 0.50, 0.86, "", "#FBFCFE", pad=0.004)
    ax.text(0.50, 0.825, "local SciForge session", fontsize=5.7, weight="bold")
    steps = [
        ("1  Upload", "structure-overview.png"),
        ("2  Describe", "Trp-cage fold + N\u2192C color"),
        ("3  Follow-up", "\u201cother than Lys8\u201d \u2192 Pro12"),
        ("4  Tool", "Kabsch RMSD in same thread"),
    ]
    for i, (head, body) in enumerate(steps):
        y = 0.665 - i * 0.165
        ax.text(0.505, y, head, fontsize=5.4, weight="bold")
        ax.text(0.505, y - 0.055, body, fontsize=5.2, color=MUTED)
        if i < 3:
            arrow(ax, (0.735, y - 0.075), (0.735, y - 0.145), color="#9AA3B2", width=0.5)


def panel_c(ax, case):
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    heading(ax, "c", "Native vs design, measured by local tools")

    overlay = ax.inset_axes([0.00, 0.26, 0.44, 0.62], projection="3d")
    draw_overlay(overlay, case, legend=False, zoom=2.15, line_width=1.5)

    diff = ax.inset_axes([0.52, 0.26, 0.30, 0.62])
    image = draw_distance_diff(diff, case, tick_every=5, label_font=4.0,
                               limit=1.8, colorbar=False)
    bar_ax = ax.inset_axes([0.855, 0.34, 0.018, 0.46])
    bar = plt.colorbar(image, cax=bar_ax, ticks=[-1.8, 0.0, 1.8])
    bar.ax.set_yticklabels(["\u22121.8", "0", "+1.8"], fontsize=4.0)
    bar.ax.tick_params(length=0, pad=1.5)
    bar.outline.set_linewidth(0.4)
    bar.set_label("\u0394 C\u03b1\u2013C\u03b1 (\u00c5)", fontsize=4.2, labelpad=1.5)

    handles = [
        Line2D([], [], color=NATIVE, lw=1.5, label="1L2Y"),
        Line2D([], [], color=CONTROL, lw=1.5,
               label=f"ESMFold native ({case.rmsd_control:.2f} \u00c5)"),
        Line2D([], [], color=DESIGN, lw=1.5, label=f"mpnn_8 ({case.rmsd_design:.2f} \u00c5)"),
    ]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(-0.01, 0.085), ncol=3,
              fontsize=4.6, frameon=False, handlelength=1.1, columnspacing=1.1,
              handletextpad=0.35, borderpad=0.0)

    native_total, design_total, added, lost = case.counts
    ax.text(0.0, 0.035,
            f"8 \u00c5 C\u03b1 contacts: {native_total} native, {design_total} design "
            f"({added} added, {lost} lost)",
            fontsize=4.6, color=MUTED)


def panel_d(ax, rows):
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    box(ax, 0.0, 0.02, 1.0, 0.96, "", "#FBFCFE", pad=0.002)
    positions = [0.10, 0.30, 0.50, 0.70, 0.90]
    for x in (0.20, 0.40, 0.60, 0.80):
        ax.plot([x, x], [0.12, 0.86], color="#D5DBE3", lw=0.4, zorder=1)
    for x, (label, value) in zip(positions, rows):
        ax.text(x, 0.66, label, ha="center", va="center", fontsize=4.5, color=MUTED)
        ax.text(x, 0.40, value, ha="center", va="center", fontsize=6.4, weight="bold")
    ax.text(0.02, 0.055,
            "Computational comparison only: pLDDT is predictor confidence, "
            "not thermodynamic stability.",
            fontsize=4.6, color=ACCENT, weight="bold", va="bottom")


def main() -> int:
    case = load_case(HERE.parent)
    width_pt = 482.0
    fig = plt.figure(figsize=(width_pt / 72.0, 6.55))
    gs = fig.add_gridspec(3, 2, height_ratios=[1.06, 1.0, 0.34], width_ratios=[0.46, 0.54],
                          hspace=0.12, wspace=0.06)
    ax_a = fig.add_subplot(gs[0, :])
    ax_b = fig.add_subplot(gs[1, 0])
    ax_c = fig.add_subplot(gs[1, 1])
    ax_d = fig.add_subplot(gs[2, :])

    panel_a(ax_a)
    panel_b(ax_b)
    panel_c(ax_c, case)
    panel_d(ax_d, [
        ("C\u03b1 RMSD", f"{case.rmsd_design:.4f} \u00c5"),
        ("All-backbone RMSD", f"{case.rmsd_backbone:.4f} \u00c5"),
        ("Mean pLDDT", f"{case.mean_plddt_design:.4f}"),
        ("C\u03b1 contacts, 8 \u00c5 (native / design)",
         f"{case.counts[0]} / {case.counts[1]}"),
        ("Native control: RMSD \u00b7 pLDDT",
         f"{case.rmsd_control:.4f} \u00c5 \u00b7 {case.mean_plddt_control:.4f}"),
    ])

    fig.subplots_adjust(left=0.008, right=0.992, top=0.985, bottom=0.012)

    for ext in ("pdf", "svg", "png"):
        kwargs = {"dpi": 300} if ext == "png" else {}
        fig.savefig(FIG / f"fig3_scientific_modalities.{ext}", format=ext,
                    facecolor="white", **kwargs)
    plt.close(fig)
    print(FIG / "fig3_scientific_modalities.pdf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
