#!/usr/bin/env python3
"""Analyse the native backbone and the design, and render the figures.

Every number written to `analysis/` is computed from the PDB files in
`inputs/`. Nothing here is hard-coded per structure.
"""
from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from scripts.geometry import kabsch_align, kabsch_rmsd

BACKBONE_ATOMS = {"N", "CA", "C", "O", "OXT"}

# Side-chain groups used for the salt-bridge scan.
ACIDIC_OXYGENS = {"ASP": {"OD1", "OD2"}, "GLU": {"OE1", "OE2"}}
BASIC_NITROGENS = {
    "ARG": {"NE", "NH1", "NH2"},
    "LYS": {"NZ"},
    "HIS": {"ND1", "NE2"},
}

# The nine ring atoms of a Trp indole, used to show that including or
# excluding CB does not change which residues the core scan reports.
INDOLE_RING = {"CG", "CD1", "CD2", "NE1", "CE2", "CE3", "CZ2", "CZ3", "CH2"}

# McGaughey et al. 1998 measure aromatic pairs two ways: R_clo, the closest
# approach of the ring atoms, and R_cen, the centroid separation. For Trp they
# take the centroid of the five-membered portion of the indole only.
AROMATIC_CENTROID_ATOMS = {
    "PHE": ("CG", "CD1", "CD2", "CE1", "CE2", "CZ"),
    "TYR": ("CG", "CD1", "CD2", "CE1", "CE2", "CZ"),
    "TRP": ("CG", "CD1", "NE1", "CE2", "CD2"),
    "HIS": ("CG", "ND1", "CD2", "CE1", "NE2"),
}
AROMATIC_RING_ATOMS = {
    "PHE": AROMATIC_CENTROID_ATOMS["PHE"],
    "TYR": AROMATIC_CENTROID_ATOMS["TYR"],
    "TRP": ("CG", "CD1", "CD2", "NE1", "CE2", "CE3", "CZ2", "CZ3", "CH2"),
    "HIS": AROMATIC_CENTROID_ATOMS["HIS"],
}
STACKING_R_CLO = 4.5
STACKING_R_CEN = 7.5

# Kumar and Nussinov additionally require the charged functional groups'
# centroids to be within the cutoff, which excludes pairs that meet edge-on.
CHARGED_GROUP_ATOMS = {
    "ASP": ("CG", "OD1", "OD2"),
    "GLU": ("CD", "OE1", "OE2"),
    "ARG": ("CZ", "NE", "NH1", "NH2"),
    "LYS": ("NZ",),
    "HIS": ("CG", "ND1", "CD2", "CE1", "NE2"),
}

SALT_BRIDGE_CUTOFF = 4.0
CORE_CUTOFF = 5.0
CONTACT_CUTOFF = 8.0

NMR_PLDDT_NOTE = (
    "Solution-NMR structure: the B-factor column is empty, so no pLDDT is defined. "
    "Not to be confused with the ESMFold prediction for the same sequence, whose "
    "pLDDT is reported in analysis/native-control.json."
)


class Atom:
    __slots__ = ("resid", "resname", "name", "element", "xyz", "bfactor")

    def __init__(self, line: str) -> None:
        self.resid = int(line[22:26])
        self.resname = line[17:20].strip().upper()
        self.name = line[12:16].strip()
        element = line[76:78].strip()
        self.element = element or self.name[0]
        self.xyz = np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])
        self.bfactor = float(line[60:66])

    @property
    def is_heavy(self) -> bool:
        return self.element.upper() != "H"

    @property
    def is_sidechain(self) -> bool:
        return self.name not in BACKBONE_ATOMS


def parse_atoms(path: Path) -> list[Atom]:
    """Read the first model of a PDB file."""
    atoms: list[Atom] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(("MODEL", "ENDMDL")) and atoms:
            break
        if line.startswith("ATOM"):
            atoms.append(Atom(line))
    if not atoms:
        raise SystemExit(f"No ATOM records in {path}")
    return atoms


def label(atoms: list[Atom], resid: int) -> str:
    """`Trp6`-style label for a residue number."""
    for atom in atoms:
        if atom.resid == resid:
            return f"{atom.resname.title()}{resid}"
    raise KeyError(resid)


def ca_trace(atoms: list[Atom]) -> tuple[np.ndarray, np.ndarray, list[int]]:
    cas = [a for a in atoms if a.name == "CA"]
    coords = np.asarray([a.xyz for a in cas])
    bfactors = np.asarray([a.bfactor for a in cas])
    return coords, bfactors, [a.resid for a in cas]


def plddt_summary(bfactors: np.ndarray) -> dict:
    """pLDDT, or an explicit null for structures that carry none.

    An NMR entry such as 1L2Y has an all-zero B-factor column. Reporting that
    as `mean_plddt: 0.0` reads as "the predictor had no confidence", which is a
    different claim from "this is not a prediction".
    """
    if not bfactors.size or float(bfactors.max()) == 0.0:
        return {"mean_plddt": None, "min_plddt": None, "plddt_note": NMR_PLDDT_NOTE}
    scale = 100.0 if float(bfactors.max()) > 1.5 else 1.0
    values = bfactors / scale
    return {
        "mean_plddt": round(float(values.mean()), 4),
        "min_plddt": round(float(values.min()), 4),
        "plddt_note": None,
    }


def backbone_coords(atoms: list[Atom]) -> np.ndarray:
    """N, CA, C, O of every residue, ordered by residue then by atom."""
    order = ["N", "CA", "C", "O"]
    by_key = {(a.resid, a.name): a.xyz for a in atoms if a.name in order}
    keys = sorted(by_key, key=lambda k: (k[0], order.index(k[1])))
    return np.asarray([by_key[k] for k in keys])


def contact_map(
    coords: np.ndarray, cutoff: float = CONTACT_CUTOFF, min_separation: int = 1
) -> np.ndarray:
    """Cα contact matrix for residue pairs at least `min_separation` apart.

    `min_separation=1` excludes the diagonal. Including it counts every
    residue as being in contact with itself, which inflates the pair count by
    one half-diagonal per structure.
    """
    distances = np.linalg.norm(coords[:, None, :] - coords[None, :, :], axis=-1)
    indices = np.arange(len(coords))
    separation = np.abs(indices[:, None] - indices[None, :])
    return ((distances <= cutoff) & (separation >= min_separation)).astype(float)


def cb_trace(atoms: list[Atom]) -> tuple[np.ndarray, list[str], list[str]]:
    """CB coordinates, falling back to CA for glycine, as CASP counts contacts."""
    by_residue: dict[int, dict[str, Atom]] = {}
    for atom in atoms:
        by_residue.setdefault(atom.resid, {})[atom.name] = atom
    coords, labels, fell_back = [], [], []
    for resid in sorted(by_residue):
        names = by_residue[resid]
        if "CB" in names:
            coords.append(names["CB"].xyz)
        elif "CA" in names:
            coords.append(names["CA"].xyz)
            fell_back.append(label(atoms, resid))
        else:
            raise SystemExit(f"Residue {resid} has neither CB nor CA")
        labels.append(label(atoms, resid))
    return np.array(coords), labels, fell_back


def ring_atoms(atoms: list[Atom], resid: int, table: dict) -> np.ndarray | None:
    """Coordinates of one residue's aromatic ring atoms, or None if incomplete."""
    resname = next((a.resname for a in atoms if a.resid == resid), None)
    wanted = table.get(resname or "")
    if not wanted:
        return None
    found = {a.name: a.xyz for a in atoms if a.resid == resid and a.name in wanted}
    if len(found) != len(wanted):
        return None
    return np.array([found[name] for name in wanted])


def aromatic_stacking(atoms: list[Atom]) -> list[dict]:
    """Aromatic pairs meeting the McGaughey criteria.

    A pair counts when R_clo < 4.5 A and/or R_cen < 7.5 A. R_clo is reported
    for the whole ring system and, for Trp, also for the five-membered portion
    alone, because the paper's centroid rule does not say which set R_clo uses
    and the two differ.
    """
    aromatics = sorted({
        a.resid for a in atoms if a.resname in AROMATIC_CENTROID_ATOMS
    })
    pairs = []
    for first, second in itertools.combinations(aromatics, 2):
        centroids = [ring_atoms(atoms, r, AROMATIC_CENTROID_ATOMS) for r in (first, second)]
        rings = [ring_atoms(atoms, r, AROMATIC_RING_ATOMS) for r in (first, second)]
        if any(c is None for c in centroids) or any(r is None for r in rings):
            continue
        r_cen = float(np.linalg.norm(centroids[0].mean(0) - centroids[1].mean(0)))
        r_clo = min(
            float(np.linalg.norm(a - b)) for a in rings[0] for b in rings[1]
        )
        r_clo_centroid_set = min(
            float(np.linalg.norm(a - b)) for a in centroids[0] for b in centroids[1]
        )
        pairs.append({
            "residues": [label(atoms, first), label(atoms, second)],
            "r_clo_angstrom": round(r_clo, 2),
            "r_clo_centroid_atoms_angstrom": round(r_clo_centroid_set, 2),
            "r_cen_angstrom": round(r_cen, 2),
            "stacking": r_clo < STACKING_R_CLO or r_cen < STACKING_R_CEN,
        })
    return pairs


def count_contacts(coords: np.ndarray, **kwargs) -> int:
    return int(contact_map(coords, **kwargs).sum() // 2)


def largest_aromatic_residue(atoms: list[Atom]) -> int:
    """Residue id of the bulkiest aromatic side chain, used as the core centre."""
    ranking = {"TRP": 3, "TYR": 2, "PHE": 1}
    candidates = {
        a.resid: ranking[a.resname] for a in atoms if a.resname in ranking
    }
    if not candidates:
        raise SystemExit("No aromatic residue to use as the hydrophobic-core centre")
    return max(candidates, key=lambda resid: (candidates[resid], -resid))


def core_distances(atoms: list[Atom], ring_only: bool = False) -> tuple[int, dict[int, float]]:
    """Minimum side-chain heavy-atom distance from every residue to the centre.

    Cutoff-independent, so a caller can apply any threshold to the same numbers.
    `ring_only` restricts the centre to the aromatic ring, dropping CB.
    """
    centre = largest_aromatic_residue(atoms)
    centre_atoms = [
        a.xyz for a in atoms
        if a.resid == centre and a.is_heavy
        and (a.name in INDOLE_RING if ring_only else a.is_sidechain)
    ]
    if not centre_atoms:
        raise SystemExit(f"No centre atoms for residue {centre}")
    distances: dict[int, float] = {}
    for atom in atoms:
        if atom.resid == centre or not atom.is_sidechain or not atom.is_heavy:
            continue
        distance = min(float(np.linalg.norm(atom.xyz - c)) for c in centre_atoms)
        distances[atom.resid] = min(distances.get(atom.resid, 1e9), distance)
    return centre, distances


def hydrophobic_core(atoms: list[Atom], cutoff: float = CORE_CUTOFF) -> dict:
    """Residues packing against the central aromatic side chain.

    Measured between side-chain heavy atoms, so the result is comparable
    between an NMR entry that carries hydrogens and a prediction that does not.
    """
    centre, distances = core_distances(atoms)
    neighbours = {r: d for r, d in distances.items() if d <= cutoff}
    return {
        "centre": label(atoms, centre),
        "cutoff_angstrom": cutoff,
        "definition": (
            "side-chain heavy atoms (CB and the aromatic ring) within the cutoff "
            "of the centre side chain"
        ),
        "residues": [
            {"residue": label(atoms, resid), "min_distance_angstrom": round(neighbours[resid], 2)}
            for resid in sorted(neighbours)
        ],
    }


def charged_group_distance(atoms: list[Atom], first: int, second: int) -> float | None:
    """Separation of two residues' charged-group centroids, or None if absent."""
    centroids = []
    for resid in (first, second):
        resname = next((a.resname for a in atoms if a.resid == resid), None)
        wanted = CHARGED_GROUP_ATOMS.get(resname or "")
        if not wanted:
            return None
        found = [a.xyz for a in atoms if a.resid == resid and a.name in wanted]
        if len(found) != len(wanted):
            return None
        centroids.append(np.array(found).mean(0))
    return round(float(np.linalg.norm(centroids[0] - centroids[1])), 2)


def salt_bridges(
    atoms: list[Atom],
    cutoff: float = SALT_BRIDGE_CUTOFF,
    acidic_any_atom: bool = False,
) -> list[dict]:
    """Acidic-to-basic pairs within the cutoff.

    By default the acidic side is the carboxyl oxygens only, which is the
    convention Donald et al. attribute to Barlow and Thornton. Setting
    `acidic_any_atom` widens it to every side-chain atom of the acidic residue,
    which is the criterion Donald et al. apply themselves; the two are not
    equivalent. Backbone atoms stay out of the wider set as well: a backbone
    carbonyl within 4 A of a Lys NZ is a hydrogen bond, not a salt bridge, and
    counting it would manufacture pairs that carry no side-chain charge.
    """
    acidic: dict[int, list[Atom]] = {}
    basic: dict[int, list[Atom]] = {}
    for atom in atoms:
        if acidic_any_atom and atom.resname in ACIDIC_OXYGENS and atom.is_sidechain:
            acidic.setdefault(atom.resid, []).append(atom)
        elif not acidic_any_atom and atom.name in ACIDIC_OXYGENS.get(atom.resname, ()):
            acidic.setdefault(atom.resid, []).append(atom)
        elif atom.name in BASIC_NITROGENS.get(atom.resname, ()):
            basic.setdefault(atom.resid, []).append(atom)
    found = []
    for acid_id, basic_id in itertools.product(sorted(acidic), sorted(basic)):
        distance = min(
            float(np.linalg.norm(a.xyz - b.xyz))
            for a, b in itertools.product(acidic[acid_id], basic[basic_id])
        )
        if distance <= cutoff:
            centroid = charged_group_distance(atoms, acid_id, basic_id)
            found.append({
                "acidic": label(atoms, acid_id),
                "basic": label(atoms, basic_id),
                "min_distance_angstrom": round(distance, 2),
                "charged_group_centroid_angstrom": centroid,
                "meets_centroid_criterion": None if centroid is None else centroid <= cutoff,
            })
    return sorted(found, key=lambda item: item["min_distance_angstrom"])


def sequence(atoms: list[Atom]) -> str:
    three_to_one = {
        "ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C",
        "GLN": "Q", "GLU": "E", "GLY": "G", "HIS": "H", "ILE": "I",
        "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P",
        "SER": "S", "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V",
    }
    seen: dict[int, str] = {}
    for atom in atoms:
        seen.setdefault(atom.resid, three_to_one[atom.resname])
    return "".join(seen[resid] for resid in sorted(seen))


def frange(start: float, stop: float, step: float) -> list[float]:
    values, current = [], start
    while current <= stop + 1e-9:
        values.append(round(current, 4))
        current += step
    return values


def sensitivity_report(native: list[Atom], design: list[Atom]) -> str:
    """Show how each reported set depends on its distance cutoff.

    None of the three cutoffs has a single agreed value in the literature, so
    the defensible claim is not that 5 A or 4 A or 8 A is correct but that the
    conclusions hold over a wide range around them. Printed, never written to
    analysis/, because it is a diagnostic rather than a result.
    """
    lines: list[str] = []

    lines.append("CENTRE ATOM SETS")
    for name, atoms in (("native", native), ("design", design)):
        centre = largest_aromatic_residue(atoms)
        for ring_only in (False, True):
            names = [
                a.name for a in atoms
                if a.resid == centre and a.is_heavy
                and (a.name in INDOLE_RING if ring_only else a.is_sidechain)
            ]
            tag = "ring only" if ring_only else "CB + ring"
            lines.append(f"  {name:7s} {tag:9s} n={len(names):2d}  {' '.join(names)}")

    lines.append("")
    lines.append("1. CORE PACKING -- minimum distance per residue, cutoff-independent")
    for name, atoms in (("native", native), ("design", design)):
        for ring_only in (False, True):
            _, distances = core_distances(atoms, ring_only)
            ordered = sorted(distances.items(), key=lambda kv: kv[1])[:9]
            tag = "ring only" if ring_only else "CB + ring"
            body = "  ".join(f"{label(atoms, r)}:{d:.2f}" for r, d in ordered)
            lines.append(f"  {name:7s} {tag:9s} {body}")

    lines.append("")
    lines.append("1b. CORE MEMBERSHIP vs CUTOFF")
    for name, atoms in (("native", native), ("design", design)):
        for ring_only in (False, True):
            _, distances = core_distances(atoms, ring_only)
            tag = "ring only" if ring_only else "CB + ring"
            lines.append(f"  --- {name}, centre = {tag} ---")
            previous = None
            for cutoff in frange(3.5, 7.0, 0.25):
                members = [label(atoms, r) for r, d in sorted(distances.items()) if d <= cutoff]
                mark = "" if members == previous else "   <-- changed"
                lines.append(f"    {cutoff:4.2f} A  n={len(members):2d}  {', '.join(members)}{mark}")
                previous = members

    lines.append("")
    lines.append("2. SALT BRIDGES vs CUTOFF")
    for name, atoms in (("native", native), ("design", design)):
        lines.append(f"  --- {name} ---")
        previous = None
        for cutoff in frange(3.0, 6.0, 0.25):
            found = salt_bridges(atoms, cutoff)
            text = "; ".join(
                f"{b['acidic']}-{b['basic']} {b['min_distance_angstrom']}" for b in found
            ) or "(none)"
            mark = "" if found == previous else "   <-- changed"
            lines.append(f"    {cutoff:4.2f} A  n={len(found)}  {text}{mark}")
            previous = found

    lines.append("")
    lines.append("2b. SALT BRIDGES UNDER THE WIDER ACIDIC SET (any SIDE-CHAIN atom of Asp/Glu)")
    for name, atoms in (("native", native), ("design", design)):
        lines.append(f"  --- {name} ---")
        previous = None
        for cutoff in frange(3.0, 6.0, 0.25):
            found = salt_bridges(atoms, cutoff, acidic_any_atom=True)
            text = "; ".join(
                f"{b['acidic']}-{b['basic']} {b['min_distance_angstrom']}" for b in found
            ) or "(none)"
            mark = "" if found == previous else "   <-- changed"
            lines.append(f"    {cutoff:4.2f} A  n={len(found)}  {text}{mark}")
            previous = found

    lines.append("")
    lines.append("2c. THE THREE SALT-BRIDGE CONVENTIONS AT 4 A, COMPARED")
    lines.append("  A pair can meet one and fail another; the centroid rule is the strictest.")
    for name, atoms in (("native", native), ("design", design)):
        strict = salt_bridges(atoms, SALT_BRIDGE_CUTOFF)
        wide = salt_bridges(atoms, SALT_BRIDGE_CUTOFF, acidic_any_atom=True)
        seen = {(b["acidic"], b["basic"]) for b in strict} | {
            (b["acidic"], b["basic"]) for b in wide
        }
        if not seen:
            lines.append(f"  {name:7s} no pair under any convention")
            continue
        for pair in sorted(seen):
            by_strict = next((b for b in strict if (b["acidic"], b["basic"]) == pair), None)
            by_wide = next((b for b in wide if (b["acidic"], b["basic"]) == pair), None)
            centroid = charged_group_distance(
                atoms,
                next(a.resid for a in atoms if label(atoms, a.resid) == pair[0]),
                next(a.resid for a in atoms if label(atoms, a.resid) == pair[1]),
            )
            lines.append(
                f"  {name:7s} {pair[0]}-{pair[1]}"
                f"  carboxylO-N={by_strict['min_distance_angstrom'] if by_strict else 'fails'}"
                f"  anyAtom-N={by_wide['min_distance_angstrom'] if by_wide else 'fails'}"
                f"  centroid={centroid}"
                f"  ({'meets' if centroid is not None and centroid <= SALT_BRIDGE_CUTOFF else 'fails'}"
                f" the centroid rule)"
            )

    lines.append("")
    lines.append("2d. AROMATIC STACKING (McGaughey: R_clo < 4.5 and/or R_cen < 7.5)")
    for name, atoms in (("native", native), ("design", design)):
        pairs = aromatic_stacking(atoms)
        if not pairs:
            aromatics = [
                label(atoms, r) for r in sorted({
                    a.resid for a in atoms if a.resname in AROMATIC_CENTROID_ATOMS
                })
            ]
            lines.append(
                f"  {name:7s} no pair: aromatic residues are {', '.join(aromatics) or 'none'}"
            )
            continue
        for pair in pairs:
            lines.append(
                f"  {name:7s} {'-'.join(pair['residues'])}"
                f"  R_clo(whole ring)={pair['r_clo_angstrom']}"
                f"  R_clo(centroid set)={pair['r_clo_centroid_atoms_angstrom']}"
                f"  R_cen={pair['r_cen_angstrom']}"
                f"  stacking={pair['stacking']}"
            )

    lines.append("")
    lines.append("3. CA-CA CONTACT COUNTS vs CUTOFF AND SEQUENCE SEPARATION (native)")
    coords, _, _ = ca_trace(native)
    lines.append(f"  {len(coords)} residues; the diagonal adds {len(coords) // 2} pairs when halved")
    lines.append("  cutoff | incl.diag | |i-j|>=1 | >=2 | >=3 | >=4")
    for cutoff in frange(6.0, 10.0, 0.5):
        distances = np.linalg.norm(coords[:, None, :] - coords[None, :, :], axis=-1)
        with_diagonal = int((distances <= cutoff).sum() // 2)
        counts = [count_contacts(coords, cutoff=cutoff, min_separation=s) for s in (1, 2, 3, 4)]
        lines.append(
            f"   {cutoff:4.1f}  |   {with_diagonal:5d}   |   {counts[0]:5d}  |"
            f" {counts[1]:3d} | {counts[2]:3d} | {counts[3]:3d}"
        )

    lines.append("")
    lines.append("3b. SAME COUNTS UNDER THE CASP CONVENTION: CB, CA for Gly, strictly <")
    for name, atoms in (("native", native), ("design", design)):
        coords, _, fell_back = cb_trace(atoms)
        lines.append(
            f"  --- {name}: {len(coords)} residues, CA used for "
            f"{', '.join(fell_back) or 'no residue'} ---"
        )
        lines.append("  cutoff | incl.diag | |i-j|>=1 | >=2 | >=3 | >=6 (CASP)")
        indices = np.arange(len(coords))
        separation = np.abs(indices[:, None] - indices[None, :])
        distances = np.linalg.norm(coords[:, None, :] - coords[None, :, :], axis=-1)
        for cutoff in frange(6.0, 10.0, 0.5):
            strict = distances < cutoff
            with_diagonal = int(strict.sum() // 2)
            counts = [int((strict & (separation >= s)).sum() // 2) for s in (1, 2, 3, 6)]
            lines.append(
                f"   {cutoff:4.1f}  |   {with_diagonal:5d}   |   {counts[0]:5d}  |"
                f" {counts[1]:3d} | {counts[2]:3d} | {counts[3]:3d}"
            )
    return "\n".join(lines)


def render_overview(atoms: list[Atom], core: dict, output: Path) -> None:
    coords, _, resids = ca_trace(atoms)
    index_of = {resid: i for i, resid in enumerate(resids)}
    fig = plt.figure(figsize=(9, 7), dpi=200)
    ax = fig.add_subplot(111, projection="3d")
    ax.plot(coords[:, 0], coords[:, 1], coords[:, 2], color="#94a3b8", linewidth=2, alpha=0.7)
    scatter = ax.scatter(
        coords[:, 0], coords[:, 1], coords[:, 2],
        c=np.arange(len(coords)), cmap="viridis", s=70,
        edgecolor="white", linewidth=0.6, depthshade=False,
    )
    # Label the centre of the core and everything packing against it.
    labelled = [core["centre"]] + [entry["residue"] for entry in core["residues"]]
    for name in labelled:
        resid = int("".join(ch for ch in name if ch.isdigit()))
        position = coords[index_of[resid]]
        ax.text(position[0], position[1], position[2], name, fontsize=8, color="#111827")
    ax.text(coords[0, 0], coords[0, 1], coords[0, 2], "N", fontsize=9, weight="bold", color="#1d4ed8")
    ax.text(coords[-1, 0], coords[-1, 1], coords[-1, 2], "C", fontsize=9, weight="bold", color="#b91c1c")
    ax.set_title(
        f"Trp-cage TC5b (1L2Y, first model) — Cα trace\n"
        f"labelled: {core['centre']} and side chains within {core['cutoff_angstrom']:g} Å of it",
        fontsize=10,
    )
    ax.set_xlabel("x (Å)"); ax.set_ylabel("y (Å)"); ax.set_zlabel("z (Å)")
    ax.view_init(elev=18, azim=35)
    cbar = fig.colorbar(scatter, ax=ax, shrink=0.65, pad=0.08)
    cbar.set_label("Residue index (N → C)")
    fig.tight_layout()
    fig.savefig(output, bbox_inches="tight")
    plt.close(fig)


def render_comparison(
    native: list[Atom], design: list[Atom], rmsd: float, contacts: int, output: Path
) -> None:
    native_ca, _, _ = ca_trace(native)
    design_ca, _, _ = ca_trace(design)
    # The two files are written in arbitrary frames; plot the superposition the
    # RMSD refers to, not the raw coordinates.
    design_ca, fitted_rmsd = kabsch_align(design_ca, native_ca)
    if abs(fitted_rmsd - rmsd) > 1e-6:
        raise SystemExit("superposed C-alpha RMSD disagrees with the reported value")
    fig = plt.figure(figsize=(13, 6), dpi=200)
    ax = fig.add_subplot(121, projection="3d")
    ax.plot(native_ca[:, 0], native_ca[:, 1], native_ca[:, 2],
            color="#94a3b8", linewidth=2.2, label="1L2Y native")
    ax.plot(design_ca[:, 0], design_ca[:, 1], design_ca[:, 2],
            color="#0ea5e9", linewidth=2.2, label="mpnn_8 design, superposed")
    ax.set_title(f"C\u03b1 overlay after Kabsch fit \u2014 RMSD {rmsd:.2f} \u00c5", fontsize=11)
    ax.set_xlabel("x (Å)"); ax.set_ylabel("y (Å)"); ax.set_zlabel("z (Å)")
    ax.view_init(elev=18, azim=35)
    ax.legend(loc="upper left", fontsize=8)

    ax2 = fig.add_subplot(122)
    fig.colorbar(
        ax2.imshow(contact_map(native_ca), cmap="Blues", interpolation="nearest"),
        ax=ax2, shrink=0.75, label=f"native contact (Cα ≤ {CONTACT_CUTOFF:g} Å)",
    )
    ax2.set_title(f"Native Cα contact map — {contacts} pairs", fontsize=11)
    ax2.set_xlabel("residue index"); ax2.set_ylabel("residue index")
    fig.tight_layout()
    fig.savefig(output, bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--native", default="1L2Y-first-model.pdb")
    parser.add_argument("--design", default="mpnn_8.pdb")
    parser.add_argument(
        "--sensitivity",
        action="store_true",
        help="Print how each reported set varies with its cutoff, and write nothing.",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    images = root / "images"; images.mkdir(exist_ok=True)
    analysis_dir = root / "analysis"; analysis_dir.mkdir(exist_ok=True)

    native_path = root / "inputs" / args.native
    design_path = root / "inputs" / args.design
    native = parse_atoms(native_path)
    design = parse_atoms(design_path)

    if args.sensitivity:
        print(sensitivity_report(native, design))
        return 0

    native_ca, native_b, _ = ca_trace(native)
    design_ca, design_b, _ = ca_trace(design)
    if len(native_ca) != len(design_ca):
        raise SystemExit(
            f"Cα counts differ: native {len(native_ca)}, design {len(design_ca)}"
        )

    rmsd = kabsch_rmsd(design_ca, native_ca)
    native_backbone = backbone_coords(native)
    design_backbone = backbone_coords(design)
    if native_backbone.shape != design_backbone.shape:
        raise SystemExit("Backbone atom counts differ; cannot superpose all-backbone")
    backbone_rmsd = kabsch_rmsd(design_backbone, native_backbone)
    contacts = count_contacts(native_ca)
    design_contacts = count_contacts(design_ca)
    core = hydrophobic_core(native)
    bridges = salt_bridges(native)

    render_overview(native, core, images / "structure-overview.png")
    render_comparison(native, design, rmsd, contacts, images / "design-comparison.png")

    native_block = {
        "file": native_path.name,
        "sequence": sequence(native),
        "residues": len(native_ca),
        "ca_contacts": contacts,
        "contact_definition": (
            f"C-alpha pairs within {CONTACT_CUTOFF:g} A with i<j (self-pairs excluded; no sequence-separation cutoff)"
        ),
        **plddt_summary(native_b),
        "hydrophobic_core": core,
        "salt_bridges": bridges,
        "aromatic_stacking": aromatic_stacking(native),
    }
    design_block = {
        "name": design_path.stem,
        "file": design_path.name,
        "sequence": sequence(design),
        "rmsd_to_native_ca": round(rmsd, 4),
        "rmsd_to_native_backbone": round(backbone_rmsd, 4),
        "rmsd_definition": (
            "Kabsch superposition; ca over 20 Calpha atoms, backbone over 80 N/CA/C/O atoms"
        ),
        "ca_contacts": design_contacts,
        "contact_definition": (
            f"C-alpha pairs within {CONTACT_CUTOFF:g} A with i<j (self-pairs excluded; no sequence-separation cutoff)"
        ),
        **plddt_summary(design_b),
        "hydrophobic_core": hydrophobic_core(design),
        "salt_bridges": salt_bridges(design),
        "aromatic_stacking": aromatic_stacking(design),
    }

    structure_analysis = {"native": native_block, "design": design_block}
    (analysis_dir / "structure-analysis.json").write_text(
        json.dumps(structure_analysis, indent=2) + "\n", encoding="utf-8"
    )

    image_summary = {
        "structure-overview.png": {
            "subject": "1L2Y first model",
            "labelled_residues": [core["centre"]]
            + [entry["residue"] for entry in core["residues"]],
            "colour_coding": "residue index, N-terminus to C-terminus",
        },
        "design-comparison.png": {
            "left": "native 1L2Y and mpnn_8 Cα overlay",
            "right": f"native Cα contact map, {CONTACT_CUTOFF:g} Å cutoff",
            "rmsd_to_native_ca": round(rmsd, 4),
            "native_contacts": contacts,
        },
    }
    (analysis_dir / "image-summary.json").write_text(
        json.dumps(image_summary, indent=2) + "\n", encoding="utf-8"
    )

    print(json.dumps(structure_analysis, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
