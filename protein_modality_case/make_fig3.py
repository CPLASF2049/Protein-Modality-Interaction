#!/usr/bin/env python3
"""Build Fig. 3: router architecture, one local session, and the structural controls.

Every panel is drawn as vector artwork so the labels keep their point size at
482 pt. One type scale is used throughout: 8 pt panel letters, 7 pt panel
titles, 6 pt box titles, 5.5 pt body text and 5 pt notes and tick labels.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from structure_panels import (CONTROL, DESIGN, MUTED, NATIVE, draw_distance_diff,
                              draw_overlay, equal_limits, load_case)

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"

# Journal-like palette: black text, low-saturation fills, one accent.
TEXT = "#111111"
ACCENT = "#B3400F"
INPUT = "#E8EEF5"
TEXT_BG = "#E6EEF7"
VISION_BG = "#EEEAF5"
TOOL_BG = "#E8F1E8"
OUT_BG = "#F4F1EA"
BORDER = "#8A94A6"

# One type scale for the whole figure.
LETTER = 8.0
TITLE = 7.0
BOX_TITLE = 6.0
BODY = 5.5
SMALL = 5.0

if any(f.name == "Arial" for f in font_manager.fontManager.ttflist):
    plt.rcParams["font.family"] = "Arial"
else:
    plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = BODY
plt.rcParams["text.color"] = TEXT
plt.rcParams["axes.edgecolor"] = BORDER
plt.rcParams["pdf.fonttype"] = 42


def box(ax, x, y, w, h, label, face, size=BODY, weight="normal", pad=0.006):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad={pad},rounding_size=0.012",
        linewidth=0.55, edgecolor=BORDER, facecolor=face, zorder=2,
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
            fontsize=size, color=TEXT, weight=weight, zorder=3, linespacing=1.3)
    return patch


def arrow(ax, start, end, color=MUTED, width=0.7, style="-|>", rad=0.0):
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle=style, mutation_scale=7,
        linewidth=width, color=color, shrinkA=1.2, shrinkB=1.2,
        connectionstyle=f"arc3,rad={rad}", zorder=1,
    ))


def heading(ax, letter, title):
    ax.text(0.0, 1.0, letter, fontsize=LETTER, weight="bold", va="top", ha="left",
            transform=ax.transAxes)
    ax.text(0.045, 1.0, title, fontsize=TITLE, weight="bold", va="top", ha="left",
            transform=ax.transAxes)


def panel_a(ax):
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    heading(ax, "a", "One router, three scientific routes")

    ax.text(0.02, 0.80, "Heterogeneous inputs", fontsize=BODY, color=MUTED, weight="bold")
    for label, y in (("Text & protocols", 0.60),
                     ("Figures & rendered views", 0.38),
                     ("Structured data & coordinates", 0.16)):
        box(ax, 0.02, y, 0.20, 0.16, label, INPUT, BODY)
        arrow(ax, (0.225, y + 0.08), (0.283, y + 0.08))

    box(ax, 0.285, 0.02, 0.43, 0.88, "", "#FFFFFF", pad=0.004)
    ax.text(0.50, 0.855, "SciForge Model Router", ha="center", va="center",
            fontsize=BOX_TITLE + 0.5, weight="bold")
    ax.text(0.50, 0.815, "& Tool Dispatch", ha="center", va="center",
            fontsize=BOX_TITLE + 0.5, weight="bold")
    box(ax, 0.305, 0.60, 0.39, 0.17, "Text Route\nscientific context + evidence boundaries",
        TEXT_BG, BODY)
    box(ax, 0.305, 0.385, 0.39, 0.19,
        "Vision Route\nvisionMode: native; translator fallback for text-only models",
        VISION_BG, BODY)
    box(ax, 0.305, 0.17, 0.39, 0.19,
        "Deterministic Tool Route\nlocal geometry, rendering, sequence tools", TOOL_BG, BODY)

    ax.text(0.50, 0.125, "Guardrail: qualitative seeing  \u2260  quantitative measurement",
            ha="center", va="center", fontsize=SMALL, color=ACCENT, weight="bold")
    ax.text(0.50, 0.075, "vision never estimates exact values from pixels",
            ha="center", va="center", fontsize=SMALL, color=ACCENT)

    box(ax, 0.76, 0.16, 0.22, 0.60, "", OUT_BG, BODY)
    ax.text(0.87, 0.665, "Fused answer", ha="center", va="center",
            fontsize=BOX_TITLE, weight="bold")
    ax.text(0.87, 0.615, "in one session", ha="center", va="center",
            fontsize=BODY, color=MUTED)
    ax.text(0.87, 0.505, "visual description\n+ exact values\n+ evidence boundaries",
            ha="center", va="center", fontsize=BODY, linespacing=1.4)
    for y in (0.655, 0.47, 0.26):
        arrow(ax, (0.715, y), (0.755, 0.46), rad=0.0 if y == 0.47 else 0.08)
    ax.text(0.87, 0.80, "same local session", ha="center", va="center",
            fontsize=SMALL, color=MUTED)
    ax.text(0.87, 0.11, "auditable record", ha="center", va="center",
            fontsize=SMALL, color=MUTED)


def panel_b(ax, case):
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    heading(ax, "b", "Visual interaction in one local session")

    # The uploaded view, redrawn as vector art: a screenshot scaled to 1.3 in
    # would carry its own labels at about 2 pt, which is unreadable.
    view = ax.inset_axes([0.02, 0.27, 0.455, 0.61], projection="3d")
    coords = case.native
    gradient = plt.get_cmap("viridis")(np.linspace(0.10, 0.90, len(coords)))
    for i in range(len(coords) - 1):
        view.plot(coords[i:i + 2, 0], coords[i:i + 2, 1], coords[i:i + 2, 2],
                  color=gradient[i], linewidth=1.4, solid_capstyle="round", zorder=2)
    view.scatter(coords[:, 0], coords[:, 1], coords[:, 2], c=np.arange(len(coords)),
                 cmap="viridis", s=16, depthshade=True, edgecolors="white",
                 linewidths=0.35, zorder=3)
    equal_limits(view, [coords], zoom=1.72)
    view.view_init(elev=28, azim=35)
    view.set_proj_type("ortho")
    view.set_axis_off()

    ax.text(0.02, 0.225, "1L2Y C\u03b1 trace, colour runs N \u2192 C",
            fontsize=SMALL, color=MUTED)

    box(ax, 0.495, 0.02, 0.50, 0.86, "", "#FBFCFE", pad=0.004)
    ax.text(0.50, 0.835, "local SciForge session", fontsize=BOX_TITLE, weight="bold")
    steps = [
        ("1  Upload", "structure-overview.png"),
        ("2  Describe", "Trp-cage fold + N\u2192C colour"),
        ("3  Follow-up", "\u201cother than Lys8\u201d \u2192 Pro12"),
        ("4  Tool", "Kabsch RMSD in the same thread"),
    ]
    for i, (head, body) in enumerate(steps):
        y = 0.675 - i * 0.165
        ax.text(0.505, y, head, fontsize=BODY, weight="bold")
        ax.text(0.505, y - 0.058, body, fontsize=SMALL, color=MUTED)
        if i < 3:
            arrow(ax, (0.735, y - 0.078), (0.735, y - 0.140), color="#9AA3B2", width=0.5)


def panel_c(ax, case):
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    heading(ax, "c", "Native vs design, measured by local tools")

    overlay = ax.inset_axes([0.00, 0.26, 0.44, 0.62], projection="3d")
    draw_overlay(overlay, case, legend=False, zoom=1.72, line_width=1.6)

    diff = ax.inset_axes([0.52, 0.26, 0.30, 0.62])
    image = draw_distance_diff(diff, case, tick_every=5, label_font=SMALL,
                               limit=1.8, colorbar=False)
    bar_ax = ax.inset_axes([0.858, 0.34, 0.016, 0.46])
    bar = plt.colorbar(image, cax=bar_ax, ticks=[-1.8, 0.0, 1.8])
    bar.ax.set_yticklabels(["\u22121.8", "0", "+1.8"], fontsize=SMALL)
    bar.ax.tick_params(length=0, pad=1.5)
    bar.outline.set_linewidth(0.4)
    bar.set_label("\u0394 C\u03b1\u2013C\u03b1 (\u00c5)", fontsize=SMALL, labelpad=1.5)

    handles = [
        Line2D([], [], color=NATIVE, lw=1.6, label="1L2Y"),
        Line2D([], [], color=CONTROL, lw=1.6,
               label=f"ESMFold native ({case.rmsd_control:.2f} \u00c5)"),
        Line2D([], [], color=DESIGN, lw=1.6, label=f"mpnn_8 ({case.rmsd_design:.2f} \u00c5)"),
    ]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(-0.01, 0.10), ncol=3,
              fontsize=SMALL, frameon=False, handlelength=1.1, columnspacing=1.1,
              handletextpad=0.35, borderpad=0.0)

    native_total, design_total, added, lost = case.counts
    ax.text(0.0, 0.045,
            f"8 \u00c5 C\u03b1 contacts: {native_total} native, {design_total} design "
            f"({added} added, {lost} lost)",
            fontsize=SMALL, color=MUTED)


def panel_d(ax, rows):
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.0, 0.97, "d", fontsize=LETTER, weight="bold", va="top", ha="left")
    box(ax, 0.0, 0.03, 1.0, 0.82, "", "#FBFCFE", pad=0.002)
    positions = [0.10, 0.30, 0.50, 0.70, 0.90]
    for x in (0.20, 0.40, 0.60, 0.80):
        ax.plot([x, x], [0.20, 0.68], color="#D5DBE3", lw=0.4, zorder=1)
    for x, (label, value) in zip(positions, rows):
        ax.text(x, 0.575, label, ha="center", va="center", fontsize=SMALL, color=MUTED)
        ax.text(x, 0.345, value, ha="center", va="center", fontsize=TITLE, weight="bold")
    ax.text(0.015, 0.105,
            "Computational comparison only: pLDDT is predictor confidence, "
            "not thermodynamic stability.",
            fontsize=SMALL, color=ACCENT, weight="bold", va="center")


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
    panel_b(ax_b, case)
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
