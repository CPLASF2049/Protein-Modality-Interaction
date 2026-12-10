#!/usr/bin/env python3
"""Fold ProteinMPNN designs with ESMFold and rank them against the input backbone."""
from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ESMFOLD_URL = "https://api.esmatlas.com/foldSequence/v1/pdb/"
WILDTYPE = "NLYIQWLKDGGPSSGRPPPS"
KD = {
    "A": 1.8, "R": -4.5, "N": -3.5, "D": -3.5, "C": 2.5, "Q": -3.5,
    "E": -3.5, "G": -0.4, "H": -3.2, "I": 4.5, "L": 3.8, "K": -3.9,
    "M": 1.9, "F": 2.8, "P": -1.6, "S": -0.8, "T": -0.7, "W": -0.9,
    "Y": -1.3, "V": 4.2,
}
CHARGE = {"D": -1, "E": -1, "K": 1, "R": 1, "H": 0.1}


def read_fasta(path: Path) -> list[tuple[str, str]]:
    records: list[tuple[str, str]] = []
    header = ""
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(">"):
            header = line[1:]
        elif line.strip():
            records.append((header, line.strip()))
    return records


def parse_ca(path: Path) -> tuple[np.ndarray, np.ndarray]:
    coords: list[list[float]] = []
    plddt: list[float] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("MODEL") and coords:
            break
        if line.startswith("ENDMDL") and coords:
            break
        if line.startswith("ATOM") and line[12:16].strip() == "CA":
            coords.append([float(line[30:38]), float(line[38:46]), float(line[46:54])])
            plddt.append(float(line[60:66]))
    return np.asarray(coords), np.asarray(plddt)


def kabsch_rmsd(a: np.ndarray, b: np.ndarray) -> float:
    a = a - a.mean(axis=0)
    b = b - b.mean(axis=0)
    u, _, vt = np.linalg.svd(a.T @ b)
    d = np.sign(np.linalg.det(u @ vt))
    rotation = u @ np.diag([1.0, 1.0, d]) @ vt
    return float(np.sqrt(((a @ rotation - b) ** 2).sum(axis=1).mean()))


def properties(sequence: str) -> tuple[float, float]:
    gravy = sum(KD.get(aa, 0.0) for aa in sequence) / len(sequence)
    charge = sum(CHARGE.get(aa, 0.0) for aa in sequence)
    return gravy, charge


def fold(sequence: str, destination: Path, retries: int = 3) -> bool:
    if destination.exists() and destination.stat().st_size > 0:
        return True
    request = urllib.request.Request(
        ESMFOLD_URL,
        data=sequence.encode("ascii"),
        headers={"Content-Type": "text/plain"},
        method="POST",
    )
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                destination.write_bytes(response.read())
            return True
        except (urllib.error.URLError, TimeoutError) as exc:
            print(f"fold failed for {sequence} (attempt {attempt}/{retries}): {exc}")
            if attempt < retries:
                time.sleep(5 * attempt)
    return False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--max-designs", type=int, default=8)
    args = parser.parse_args()

    root = args.root.resolve()
    native_path = root / "data" / "1L2Y-first-model.pdb"
    fasta_path = root / "results" / "proteinmpnn-designs.fa"
    structures = root / "results" / "structures"
    structures.mkdir(parents=True, exist_ok=True)

    native_ca, _ = parse_ca(native_path)
    records = read_fasta(fasta_path)[: args.max_designs + 1]

    rows = []
    for index, (header, sequence) in enumerate(records[1:], start=1):
        destination = structures / f"mpnn_{index}.pdb"
        if not fold(sequence, destination):
            continue
        ca, plddt = parse_ca(destination)
        if len(ca) != len(native_ca):
            print(f"skip {sequence}: CA count {len(ca)} != {len(native_ca)}")
            continue
        score = None
        if "score=" in header:
            score = float(header.split("score=", 1)[1].split(",", 1)[0])
        recovery = sum(a == b for a, b in zip(sequence, WILDTYPE)) / len(WILDTYPE)
        gravy, charge = properties(sequence)
        rows.append({
            "design": f"mpnn_{index}",
            "sequence": sequence,
            "proteinmpnn_score": score,
            "seq_recovery": round(recovery, 2),
            "mean_plddt": round(float(plddt.mean()), 2),
            "min_plddt": round(float(plddt.min()), 2),
            "rmsd_to_1L2Y": round(kabsch_rmsd(ca, native_ca), 2),
            "gravy": round(gravy, 2),
            "net_charge": round(charge, 2),
        })

    frame = pd.DataFrame(rows)
    if not frame.empty:
        frame = frame.sort_values(["mean_plddt", "rmsd_to_1L2Y"], ascending=[False, True])
    frame.to_csv(root / "results" / "scores.csv", index=False)

    summary = {
        "paper": "ProteinMPNN (Dauparas et al., Science 2022, doi:10.1126/science.add2187)",
        "backbone": "Trp-cage TC5b, PDB 1L2Y first model",
        "designs_requested": len(records) - 1,
        "designs_folded": len(frame),
        "best": frame.iloc[0].to_dict() if not frame.empty else None,
        "limitations": [
            "Computational foldability check only; no experimental validation.",
            "ProteinMPNN designs against a 20-residue mini-protein; not a paper benchmark target.",
        ],
    }
    (root / "results" / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
