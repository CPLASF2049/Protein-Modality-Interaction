#!/usr/bin/env python3
"""Render protein backbone views and a native-vs-design contact-map comparison."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D


def parse_ca(path: Path) -> tuple[np.ndarray, np.ndarray, list[str], list[int]]:
    coords, plddt, names, resids = [], [], [], []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("ENDMDL") and coords:
            break
        if line.startswith("ATOM") and line[12:16].strip() == "CA":
            coords.append([float(line[30:38]), float(line[38:46]), float(line[46:54])])
            plddt.append(float(line[60:66]))
            names.append(line[17:20].strip().title())
            resids.append(int(line[22:26]))
    return np.asarray(coords), np.asarray(plddt), names, resids


def kabsch_rmsd(a: np.ndarray, b: np.ndarray) -> float:
    a = a - a.mean(axis=0)
    b = b - b.mean(axis=0)
    u, _, vt = np.linalg.svd(a.T @ b)
    d = np.sign(np.linalg.det(u @ vt))
    rotation = u @ np.diag([1.0, 1.0, d]) @ vt
    return float(np.sqrt(((a @ rotation - b) ** 2).sum(axis=1).mean()))


def contact_map(coords: np.ndarray, cutoff: float = 8.0) -> np.ndarray:
    distances = np.linalg.norm(coords[:, None, :] - coords[None, :, :], axis=-1)
    return (distances <= cutoff).astype(float)


def overview(native: Path, output: Path) -> dict:
    coords, plddt, names, resids = parse_ca(native)
    fig = plt.figure(figsize=(9, 7), dpi=200)
    ax = fig.add_subplot(111, projection="3d")
    ax.plot(coords[:, 0], coords[:, 1], coords[:, 2], color="#94a3b8", linewidth=2, alpha=0.7)
    scatter = ax.scatter(
        coords[:, 0], coords[:, 1], coords[:, 2],
        c=np.arange(len(coords)), cmap="viridis", s=70, edgecolor="white", linewidth=0.6, depthshade=False
    )
    # annotate the hydrophobic core and the polyproline helix
    for index in [5, 7, 16, 18, 19]:
        ax.text(coords[index, 0], coords[index, 1], coords[index, 2],
                f"{names[index]}{resids[index]}", fontsize=8, color="#111827")
    ax.text(coords[0, 0], coords[0, 1], coords[0, 2], "N", fontsize=9, weight="bold", color="#1d4ed8")
    ax.text(coords[-1, 0], coords[-1, 1], coords[-1, 2], "C", fontsize=9, weight="bold", color="#b91c1c")
    ax.set_title("Trp-cage TC5b (1L2Y, first model) — Cα trace", fontsize=11)
    ax.set_xlabel("x (Å)"); ax.set_ylabel("y (Å)"); ax.set_zlabel("z (Å)")
    ax.view_init(elev=18, azim=35)
    cbar = fig.colorbar(scatter, ax=ax, shrink=0.65, pad=0.08)
    cbar.set_label("Residue index (N → C)")
    fig.tight_layout()
    fig.savefig(output, bbox_inches="tight")
    plt.close(fig)
    return {
        "residues": len(coords),
        "mean_plddt": float(plddt.mean()),
        "min_plddt": float(plddt.min()),
        "hydrophobic_core": ["Trp6", "Leu7", "Pro17", "Pro18", "Pro19"],
    }


def design_comparison(native: Path, design: Path, output: Path) -> dict:
    native_ca, native_plddt, _, _ = parse_ca(native)
    design_ca, design_plddt, _, _ = parse_ca(design)
    rmsd = kabsch_rmsd(design_ca, native_ca)

    fig = plt.figure(figsize=(13, 6), dpi=200)
    ax = fig.add_subplot(121, projection="3d")
    ax.plot(native_ca[:, 0], native_ca[:, 1], native_ca[:, 2], color="#94a3b8", linewidth=2.2, label="1L2Y native")
    ax.plot(design_ca[:, 0], design_ca[:, 1], design_ca[:, 2], color="#0ea5e9", linewidth=2.2, label="mpnn_8 design")
    ax.set_title(f"Backbone overlay — RMSD {rmsd:.2f} Å", fontsize=11)
    ax.set_xlabel("x (Å)"); ax.set_ylabel("y (Å)"); ax.set_zlabel("z (Å)")
    ax.view_init(elev=18, azim=35)
    ax.legend(loc="upper left", fontsize=8)

    ax2 = fig.add_subplot(122)
    fig.colorbar(
        ax2.imshow(contact_map(native_ca), cmap="Blues", interpolation="nearest"),
        ax=ax2, shrink=0.75, label="native contact (Cα ≤ 8 Å)"
    )
    ax2.set_title("Native Cα contact map", fontsize=11)
    ax2.set_xlabel("residue index"); ax2.set_ylabel("residue index")
    fig.tight_layout()
    fig.savefig(output, bbox_inches="tight")
    plt.close(fig)
    return {
        "design": design.name,
        "rmsd_to_native": round(rmsd, 3),
        "design_mean_plddt": float(design_plddt.mean()),
        "native_mean_plddt": float(native_plddt.mean()),
        "native_contacts": int(contact_map(native_ca).sum() // 2),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve()
    images = root / "images"; images.mkdir(exist_ok=True)
    native = root / "inputs" / "1L2Y-first-model.pdb"
    design = root / "inputs" / "mpnn_8.pdb"
    if not design.exists():
        design = root.parent / "proteinmpnn-trp-cage-en" / "structures" / "mpnn_8.pdb"
    if not native.exists():
        native = root.parent / "proteinmpnn-trp-cage-en" / "native-1L2Y.pdb"
    summary = {
        "overview": overview(native, images / "structure-overview.png"),
        "comparison": design_comparison(native, design, images / "design-comparison.png"),
    }
    (root / "analysis" / "image-summary.json").parent.mkdir(exist_ok=True)
    (root / "analysis" / "image-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
