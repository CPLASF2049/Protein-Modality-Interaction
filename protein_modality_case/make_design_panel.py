#!/usr/bin/env python3
"""Appendix G, Fig. G2: superposed C-alpha traces and the distance-difference map.

Left: 1L2Y, the ESMFold prediction for the native sequence, and the mpnn_8
design after Kabsch superposition. Right: design-minus-native C-alpha distance
change, with the pairs that cross the 8 A contact cutoff outlined.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Patch

from structure_panels import (CONTROL, DESIGN, MUTED, NATIVE, draw_distance_diff,
                              draw_overlay, load_case)

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"

if any(f.name == "Arial" for f in font_manager.fontManager.ttflist):
    plt.rcParams["font.family"] = "Arial"
else:
    plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 6.2
plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["axes.edgecolor"] = "#8A94A6"
plt.rcParams["axes.linewidth"] = 0.5


def main() -> int:
    case = load_case(HERE.parent)
    native_total, design_total, added, lost = case.counts

    fig = plt.figure(figsize=(482 / 72.0, 2.62))

    ax_a = fig.add_axes([0.005, 0.24, 0.45, 0.70], projection="3d")
    draw_overlay(ax_a, case, legend=False, zoom=3.6, line_width=1.6)

    ax_b = fig.add_axes([0.585, 0.27, 0.245, 0.64])
    image = draw_distance_diff(ax_b, case, residue_labels=True, label_font=4.5,
                               limit=1.8, colorbar=False)
    cax = fig.add_axes([0.845, 0.31, 0.012, 0.52])
    bar = fig.colorbar(image, cax=cax, ticks=[-1.8, 0.0, 1.8])
    bar.ax.set_yticklabels(["\u22121.8", "0", "+1.8"], fontsize=4.5)
    bar.ax.tick_params(length=0, pad=2)
    bar.outline.set_linewidth(0.4)
    bar.set_label("\u0394 C\u03b1\u2013C\u03b1 distance (\u00c5)", fontsize=4.7, labelpad=2.0)

    fig.text(0.005, 0.965, "a", fontsize=8.0, weight="bold", va="top")
    fig.text(0.028, 0.965, "C\u03b1 traces after Kabsch superposition",
             fontsize=6.4, weight="bold", va="top")
    fig.text(0.585, 0.965, "b", fontsize=8.0, weight="bold", va="top")
    fig.text(0.608, 0.965, "design \u2212 native C\u03b1\u2013C\u03b1 distance",
             fontsize=6.4, weight="bold", va="top")

    handles = [
        Patch(facecolor=NATIVE, edgecolor=NATIVE, label="1L2Y (NMR, model 1)"),
        Patch(facecolor=CONTROL, edgecolor=CONTROL,
              label=f"native sequence, ESMFold ({case.rmsd_control:.2f} \u00c5)"),
        Patch(facecolor=DESIGN, edgecolor=DESIGN,
              label=f"design mpnn_8 ({case.rmsd_design:.2f} \u00c5)"),
    ]
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.012, 0.105),
               ncol=3, fontsize=4.8, frameon=False, handlelength=1.5,
               columnspacing=1.4, handletextpad=0.4)

    fig.text(0.585, 0.095,
             f"8 \u00c5 C\u03b1 contacts: {native_total} native, {design_total} design\n"
             f"{added} added, {lost} lost; outlined cells cross the cutoff",
             fontsize=4.7, color=MUTED, va="top", linespacing=1.35)
    fig.text(0.012, 0.015,
             "Axis residues are the native hydrophobic core around Trp6; "
             "blue = shorter in the design, magenta = longer.",
             fontsize=4.7, color=MUTED)

    for ext in ("pdf", "svg", "png"):
        kwargs = {"dpi": 600} if ext == "png" else {}
        fig.savefig(FIG / f"fig_design_controls.{ext}", format=ext, facecolor="white", **kwargs)
    plt.close(fig)
    print(FIG / "fig_design_controls.pdf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
