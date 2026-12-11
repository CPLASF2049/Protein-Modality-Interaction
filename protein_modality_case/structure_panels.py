#!/usr/bin/env python3
"""C-alpha superposition and difference panels shared by Fig. 3 and Appendix G.

Fig. 3 and the appendix figure draw the same three traces and the same
distance-difference map, so the geometry lives here once. The loader checks
every number against ``analysis/structure-analysis.json`` and
``analysis/native-control.json`` before anything is drawn: a disagreement is
an error, not a warning.

Both ESMFold models are stored in their own arbitrary frames and are superposed
on the 1L2Y C-alpha trace with Kabsch before plotting. Plotting the raw
coordinates would show three unrelated orientations and an "overlay" of 9.8 A.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import sys

import numpy as np

# One Kabsch implementation for the whole case: scripts/geometry.py. Running
# these figure scripts from inside protein_modality_case/ puts only this
# directory on sys.path, so the repository root is added explicitly.
_ROOT = str(Path(__file__).resolve().parents[1])
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from scripts.geometry import kabsch_align  # noqa: E402

CUTOFF = 8.0

# Colour-blind-safe palette shared by every protein panel.
NATIVE = "#3F3F3F"
CONTROL = "#009E73"
DESIGN = "#D55E00"
MUTED = "#6B7280"

# Distance change: shorter in the design (blue) to longer (red).
DIVERGING = ("#2C7BB6", "#F7F7F7", "#C51B7D")


@dataclass(frozen=True)
class Case:
    """Everything the panels need, already superposed and cross-checked."""

    native: np.ndarray
    control: np.ndarray
    design: np.ndarray
    residues: list[tuple[str, int]]
    native_contacts: np.ndarray
    design_contacts: np.ndarray
    core: list[int]
    rmsd_design: float
    rmsd_backbone: float
    rmsd_control: float
    mean_plddt_design: float
    mean_plddt_control: float

    @property
    def distance_delta(self) -> np.ndarray:
        """Design C-alpha distance minus native distance, diagonal masked."""
        delta = _distances(self.design) - _distances(self.native)
        return np.ma.masked_array(delta, mask=np.eye(len(delta), dtype=bool))

    @property
    def counts(self) -> tuple[int, int, int, int]:
        """(native total, design total, added, lost) under the 8 A cutoff."""
        native_total = int(self.native_contacts.sum() // 2)
        design_total = int(self.design_contacts.sum() // 2)
        added = int((self.design_contacts & ~self.native_contacts).sum() // 2)
        lost = int((self.native_contacts & ~self.design_contacts).sum() // 2)
        return native_total, design_total, added, lost

    @property
    def flips(self) -> list[tuple[int, int]]:
        """Residue-index pairs whose contact state changes, as (row, column)."""
        changed = self.design_contacts ^ self.native_contacts
        return sorted((int(i), int(j)) for i, j in np.argwhere(np.triu(changed)))


def _distances(coords: np.ndarray) -> np.ndarray:
    coords = np.asarray(coords, dtype=float)
    return np.linalg.norm(coords[:, None, :] - coords[None, :, :], axis=-1)


def read_ca(path: str | Path) -> tuple[np.ndarray, list[tuple[str, int]]]:
    """Return C-alpha coordinates and (residue name, number) for the first model."""
    coords: list[list[float]] = []
    residues: list[tuple[str, int]] = []
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("ENDMDL") and coords:
            break
        if line.startswith("ATOM") and line[12:16].strip() == "CA":
            coords.append([float(line[30:38]), float(line[38:46]), float(line[46:54])])
            residues.append((line[17:20].strip().title(), int(line[22:26])))
    if not coords:
        raise ValueError(f"no C-alpha atoms in {path}")
    return np.asarray(coords, dtype=float), residues


def contact_matrix(coords: np.ndarray, cutoff: float = CUTOFF) -> np.ndarray:
    """Symmetric C-alpha contact matrix; the diagonal is always False."""
    matrix = _distances(coords) <= cutoff
    np.fill_diagonal(matrix, False)
    return matrix


def load_case(root: str | Path) -> Case:
    """Read the inputs, superpose both ESMFold models, and verify the JSON."""
    root = Path(root)
    analysis = json.loads((root / "analysis" / "structure-analysis.json").read_text(encoding="utf-8"))
    control_json = json.loads((root / "analysis" / "native-control.json").read_text(encoding="utf-8"))

    native, residues = read_ca(root / "inputs" / "1L2Y-first-model.pdb")
    control_raw, _ = read_ca(root / "inputs" / "native.esmfold.pdb")
    design_raw, _ = read_ca(root / "inputs" / "mpnn_8.pdb")
    if not len(native) == len(control_raw) == len(design_raw):
        raise ValueError("C-alpha counts differ between the three structures")

    control, rmsd_control = kabsch_align(control_raw, native)
    design, rmsd_design = kabsch_align(design_raw, native)

    if round(rmsd_design, 4) != round(float(analysis["design"]["rmsd_to_native_ca"]), 4):
        raise ValueError("design RMSD disagrees with structure-analysis.json")
    if round(rmsd_control, 4) != round(float(control_json["ca_rmsd_to_1L2Y"]), 4):
        raise ValueError("native-control RMSD disagrees with native-control.json")

    native_contacts = contact_matrix(native)
    design_contacts = contact_matrix(design)
    if int(native_contacts.sum() // 2) != int(analysis["native"]["ca_contacts"]):
        raise ValueError("native contact count disagrees with structure-analysis.json")
    if int(design_contacts.sum() // 2) != int(analysis["design"]["ca_contacts"]):
        raise ValueError("design contact count disagrees with structure-analysis.json")

    core_names = [entry["residue"] for entry in analysis["native"]["hydrophobic_core"]["residues"]]
    core = [resid - 1 for name, resid in residues if f"{name}{resid}" in core_names]

    return Case(
        native=native,
        control=control,
        design=design,
        residues=residues,
        native_contacts=native_contacts,
        design_contacts=design_contacts,
        core=core,
        rmsd_design=rmsd_design,
        rmsd_backbone=float(analysis["design"]["rmsd_to_native_backbone"]),
        rmsd_control=rmsd_control,
        mean_plddt_design=float(analysis["design"]["mean_plddt"]),
        mean_plddt_control=float(control_json["mean_plddt"]),
    )


def equal_limits(ax, arrays: list[np.ndarray], margin: float = 0.06,
                 zoom: float = 1.0) -> None:
    """Give a 3D axis one cube that contains every trace without distortion."""
    stacked = np.vstack(arrays)
    centre = stacked.mean(axis=0)
    span = float((stacked.max(axis=0) - stacked.min(axis=0)).max()) * (1.0 + margin)
    half = span / 2.0
    ax.set_xlim(centre[0] - half, centre[0] + half)
    ax.set_ylim(centre[1] - half, centre[1] + half)
    ax.set_zlim(centre[2] - half, centre[2] + half)
    ax.set_box_aspect((1.0, 1.0, 1.0), zoom=zoom)


def draw_overlay(ax, case: Case, *, legend: bool = True, legend_font: float = 4.6,
                 line_width: float = 1.5, title: str | None = None,
                 zoom: float = 1.0, orthographic: bool = True):
    """Draw the three superposed C-alpha traces on a 3D axis."""
    ax.plot(*case.native.T, color=NATIVE, lw=line_width, label="1L2Y (NMR, model 1)", zorder=3)
    ax.plot(*case.control.T, color=CONTROL, lw=line_width * 0.85,
            label=f"native sequence, ESMFold ({case.rmsd_control:.2f} \u00c5)", zorder=2)
    ax.plot(*case.design.T, color=DESIGN, lw=line_width,
            label=f"design mpnn_8 ({case.rmsd_design:.2f} \u00c5)", zorder=4)
    equal_limits(ax, [case.native, case.control, case.design], zoom=zoom)
    ax.view_init(elev=18, azim=35)
    if orthographic:
        ax.set_proj_type("ortho")
    ax.set_axis_off()
    if title:
        ax.set_title(title, fontsize=6.0, pad=-1.0)
    if legend:
        ax.legend(loc="upper left", bbox_to_anchor=(-0.04, 1.0), fontsize=legend_font,
                  frameon=False, handlelength=1.3, borderpad=0.0, labelspacing=0.3,
                  handletextpad=0.35)
    return ax


def draw_distance_diff(ax, case: Case, *, tick_step: int = 5, residue_labels: bool = False,
                       label_font: float = 4.6, colorbar: bool = True,
                       orientation: str = "vertical", mark_flips: bool = True,
                       limit: float = 1.8, title: str | None = None):
    """Draw the design-minus-native C-alpha distance map, 8 A flips marked."""
    from matplotlib import colors as mcolors
    from matplotlib.patches import Rectangle

    cmap = mcolors.LinearSegmentedColormap.from_list("delta", DIVERGING)
    cmap.set_bad("white")
    norm = mcolors.TwoSlopeNorm(vmin=-limit, vcenter=0.0, vmax=limit)
    image = ax.imshow(case.distance_delta, cmap=cmap, norm=norm,
                      interpolation="nearest", origin="lower")

    if mark_flips:
        for row, column in case.flips:
            for r, c in {(row, column), (column, row)}:
                ax.add_patch(Rectangle((c - 0.5, r - 0.5), 1.0, 1.0, fill=False,
                                       edgecolor="#111111", linewidth=0.55, zorder=4))

    size = len(case.native_contacts)
    if residue_labels:
        ticks = case.core
        labels = [f"{case.residues[i][0][:3]}{case.residues[i][1]}" for i in ticks]
        ax.set_xticks(ticks); ax.set_yticks(ticks)
        ax.set_xticklabels(labels, fontsize=label_font, rotation=90)
        ax.set_yticklabels(labels, fontsize=label_font)
    else:
        ticks = list(range(0, size, tick_step))
        if size - 1 not in ticks:
            ticks.append(size - 1)
        ax.set_xticks(ticks); ax.set_yticks(ticks)
        ax.set_xticklabels([str(i + 1) for i in ticks], fontsize=label_font)
        ax.set_yticklabels([str(i + 1) for i in ticks], fontsize=label_font)
    ax.tick_params(width=0.4, length=1.6, pad=1.4)
    for spine in ax.spines.values():
        spine.set_linewidth(0.4)
    ax.set_xlabel("residue", fontsize=label_font + 0.6, labelpad=1.0)
    ax.set_ylabel("residue", fontsize=label_font + 0.6, labelpad=1.0)
    if title:
        ax.set_title(title, fontsize=6.0, pad=2.0)

    if not colorbar:
        return image

    if orientation == "horizontal":
        bar = ax.figure.colorbar(image, ax=ax, orientation="horizontal",
                                 fraction=0.10, pad=0.16, aspect=14, shrink=0.92)
        bar.set_ticks([-limit, 0.0, limit])
        bar.set_ticklabels([f"\u2212{limit:g}", "0", f"+{limit:g}"])
        bar.set_label("\u0394 C\u03b1\u2013C\u03b1 distance (\u00c5)", fontsize=label_font)
    else:
        bar = ax.figure.colorbar(image, ax=ax, orientation="vertical",
                                 fraction=0.06, pad=0.03, shrink=0.85, aspect=10)
        bar.set_ticks([-limit, 0.0, limit])
        bar.set_ticklabels([f"\u2212{limit:g}", "0", f"+{limit:g}"])
        bar.set_label("\u0394 distance (\u00c5)", fontsize=label_font)
    bar.ax.tick_params(labelsize=label_font, length=0, pad=2)
    bar.outline.set_linewidth(0.4)
    return image
