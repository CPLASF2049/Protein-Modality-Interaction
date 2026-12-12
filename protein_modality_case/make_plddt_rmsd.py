#!/usr/bin/env python3
"""Appendix G, Fig. G3: pLDDT against C-alpha RMSD for the folded designs.

Single-column figure (88 mm). The selected design is marked, and the native
sequence control is drawn as a reference point: it is closer to 1L2Y than any
design at almost the same pLDDT.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIG = HERE / "figures"

BLUE = "#0072B2"
ORANGE = "#D55E00"
GREY = "#7F7F7F"

if any(f.name == "Arial" for f in font_manager.fontManager.ttflist):
    plt.rcParams["font.family"] = "Arial"
else:
    plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 5.5
plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["axes.edgecolor"] = "#8A94A6"
plt.rcParams["axes.linewidth"] = 0.5


def main() -> int:
    rows = list(csv.DictReader((ROOT / "analysis" / "designs.csv").open(encoding="utf-8")))
    analysis = json.loads((ROOT / "analysis" / "structure-analysis.json").read_text(encoding="utf-8"))
    native = json.loads((ROOT / "analysis" / "native-control.json").read_text(encoding="utf-8"))

    recorded = {row["design"]: row for row in rows}
    if "mpnn_8" not in recorded or len(rows) != 6:
        raise SystemExit("designs.csv must hold the six folded designs")
    # mpnn_8 is reported at full precision from the analysis JSON everywhere else;
    # the CSV carries the same values rounded to two decimals.
    if abs(float(recorded["mpnn_8"]["mean_plddt"]) - analysis["design"]["mean_plddt"]) > 0.005:
        raise SystemExit("designs.csv and structure-analysis.json disagree on mpnn_8 pLDDT")
    if abs(float(recorded["mpnn_8"]["rmsd_to_1L2Y"]) - analysis["design"]["rmsd_to_native_ca"]) > 0.005:
        raise SystemExit("designs.csv and structure-analysis.json disagree on mpnn_8 RMSD")

    others = [(row["design"], float(row["rmsd_to_1L2Y"]), float(row["mean_plddt"]))
              for row in rows if row["design"] != "mpnn_8"]
    selected = (analysis["design"]["rmsd_to_native_ca"], analysis["design"]["mean_plddt"])
    control = (native["ca_rmsd_to_1L2Y"], native["mean_plddt"])

    fig, ax = plt.subplots(figsize=(88 / 25.4, 66 / 25.4))
    fig.subplots_adjust(left=0.155, right=0.985, top=0.86, bottom=0.135)

    ax.scatter([point[1] for point in others], [point[2] for point in others],
               s=20, facecolors="white", edgecolors=GREY, linewidths=0.8, zorder=3)
    ax.scatter(*selected, s=34, marker="s", color=ORANGE, edgecolors="white",
               linewidths=0.5, zorder=5)
    ax.scatter(*control, s=38, marker="o", facecolors="none", edgecolors=BLUE,
               linewidths=1.2, zorder=4)

    for name, rmsd, plddt in others:
        ax.annotate(name.replace("mpnn_", "m"), (rmsd, plddt), xytext=(2.6, 2.2),
                    textcoords="offset points", fontsize=5.0, color=GREY)
    ax.annotate("m8", selected, xytext=(-16.0, 2.5), textcoords="offset points",
                fontsize=5.0, color=ORANGE, weight="bold")

    ax.annotate("", xy=(0.748, 0.9165), xytext=(0.876, 0.9210),
                arrowprops=dict(arrowstyle="-|>", color="#888888", lw=0.5, mutation_scale=4))
    ax.text(0.885, 0.9285, "selected for the highest pLDDT;\nnot for the smallest RMSD",
            fontsize=5.0, color="#333333", va="top", ha="left", linespacing=1.35)

    ax.set_xlim(0.45, 1.52)
    ax.set_ylim(0.833, 0.933)
    ax.set_xticks([0.5, 0.7, 0.9, 1.1, 1.3, 1.5])
    ax.set_yticks([0.84, 0.86, 0.88, 0.90, 0.92])
    ax.set_xlabel("C\u03b1 RMSD to 1L2Y (\u00c5); lower is better", fontsize=6.0, labelpad=2.5)
    ax.set_ylabel("mean pLDDT (ESMFold)", fontsize=6.0, labelpad=2.5)
    ax.tick_params(labelsize=5.0, width=0.5, length=2.2, pad=1.5)
    ax.grid(axis="y", color="#E8E8E8", linewidth=0.5)
    ax.set_axisbelow(True)

    ax.legend(
        handles=[
            Line2D([], [], marker="o", linestyle="none", markersize=3.4,
                   markerfacecolor="white", markeredgecolor=GREY, markeredgewidth=0.8,
                   label="folded designs"),
            Line2D([], [], marker="s", linestyle="none", markersize=3.6,
                   markerfacecolor=ORANGE, markeredgecolor="white", label="mpnn_8 (selected)"),
            Line2D([], [], marker="o", linestyle="none", markersize=4.0,
                   markerfacecolor="none", markeredgecolor=BLUE, markeredgewidth=1.2,
                   label="native control"),
        ],
        loc="lower left", bbox_to_anchor=(-0.01, 1.005), ncol=3, fontsize=5.0,
        frameon=False, handletextpad=0.25, columnspacing=0.9, borderpad=0.0,
    )

    for ext in ("pdf", "svg", "png"):
        kwargs = {"dpi": 600} if ext == "png" else {}
        fig.savefig(FIG / f"fig_plddt_rmsd.{ext}", format=ext, facecolor="white", **kwargs)
    plt.close(fig)
    print(FIG / "fig_plddt_rmsd.pdf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
