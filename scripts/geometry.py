"""Deterministic protein geometry helpers used by the case study."""
from __future__ import annotations

from pathlib import Path

import numpy as np


def parse_ca(path: str | Path) -> tuple[np.ndarray, np.ndarray]:
    """Return C-alpha coordinates and pLDDT values from a PDB file.

    Only the first model is read. The ESMFold B-factor column is interpreted
    as pLDDT on a 0-1 scale.
    """
    coords: list[list[float]] = []
    plddt: list[float] = []
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("MODEL") and coords:
            break
        if line.startswith("ENDMDL") and coords:
            break
        if line.startswith("ATOM") and line[12:16].strip() == "CA":
            coords.append([float(line[30:38]), float(line[38:46]), float(line[46:54])])
            plddt.append(float(line[60:66]))
    if not coords:
        raise ValueError(f"No C-alpha atoms found in {path}")
    return np.asarray(coords, dtype=float), np.asarray(plddt, dtype=float)


def kabsch_align(a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, float]:
    """Superpose ``a`` on ``b`` and return the moved copy together with its RMSD.

    Both arrays must have shape (N, 3). The fit is invariant to translation and
    rotation; callers that draw an overlay use the returned coordinates so the
    picture shows the same superposition the RMSD describes.
    """
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    if a.shape != b.shape or a.ndim != 2 or a.shape[1] != 3:
        raise ValueError("kabsch_align expects two arrays with shape (N, 3)")
    a_centred = a - a.mean(axis=0)
    b_centred = b - b.mean(axis=0)
    u, _, vt = np.linalg.svd(a_centred.T @ b_centred)
    d = np.sign(np.linalg.det(u @ vt))
    rotation = u @ np.diag([1.0, 1.0, d]) @ vt
    aligned = a_centred @ rotation + b.mean(axis=0)
    rmsd = float(np.sqrt(((aligned - b) ** 2).sum(axis=1).mean()))
    return aligned, rmsd


def kabsch_rmsd(a: np.ndarray, b: np.ndarray) -> float:
    """Root-mean-square deviation after optimal rigid superposition.

    Both arrays must have shape (N, 3). The function is invariant to
    translation and rotation and is symmetric for equal-length arrays.
    """
    try:
        return kabsch_align(a, b)[1]
    except ValueError as error:
        raise ValueError("kabsch_rmsd expects two arrays with shape (N, 3)") from error


def all_backbone_rmsd(a: np.ndarray, b: np.ndarray) -> float:
    """Alias for Kabsch RMSD over an arbitrary set of matching atoms."""
    return kabsch_rmsd(a, b)


def horn_rmsd(a: np.ndarray, b: np.ndarray) -> float:
    """Independent quaternion (Horn) implementation of the same RMSD.

    Used only for cross-checking ``kabsch_rmsd``; both must agree on the
    same atom set.
    """
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    if a.shape != b.shape or a.ndim != 2 or a.shape[1] != 3:
        raise ValueError("horn_rmsd expects two arrays with shape (N, 3)")
    a = a - a.mean(axis=0)
    b = b - b.mean(axis=0)
    covariance = a.T @ b
    sxx, sxy, sxz = covariance[0]
    syx, syy, syz = covariance[1]
    szx, szy, szz = covariance[2]
    k = np.array([
        [sxx + syy + szz, syz - szy, szx - sxz, sxy - syx],
        [syz - szy, sxx - syy - szz, sxy + syx, szx + sxz],
        [szx - sxz, sxy + syx, -sxx + syy - szz, syz + szy],
        [sxy - syx, szx + sxz, syz + szy, -sxx - syy + szz],
    ], dtype=float)
    largest = float(np.linalg.eigvalsh(k)[-1])
    numerator = float((a * a).sum() + (b * b).sum() - 2.0 * largest)
    return float(np.sqrt(max(numerator, 0.0) / len(a)))
