#!/usr/bin/env python3
"""Extract the first NMR model of PDB 1L2Y and its native sequence."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

AA3_TO_1 = {
    "ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C",
    "GLN": "Q", "GLU": "E", "GLY": "G", "HIS": "H", "ILE": "I",
    "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P",
    "SER": "S", "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--case-root", required=True, type=Path)
    parser.add_argument("--chain", default="A")
    args = parser.parse_args()

    lines = args.source.read_text(encoding="utf-8", errors="replace").splitlines()
    model_starts = [i for i, line in enumerate(lines) if line.startswith("MODEL")]
    if model_starts:
        start = model_starts[0] + 1
        end = next(
            (i for i in range(start, len(lines)) if lines[i].startswith("ENDMDL")),
            len(lines),
        )
    else:
        atom_indices = [i for i, line in enumerate(lines) if line.startswith(("ATOM  ", "HETATM"))]
        if not atom_indices:
            raise SystemExit("No ATOM records found")
        start, end = atom_indices[0], atom_indices[-1] + 1

    selected = lines[start:end]
    atoms = [
        line for line in selected
        if line.startswith("ATOM  ") and len(line) >= 27 and line[21:22] == args.chain
    ]
    if not atoms:
        raise SystemExit(f"No ATOM records for chain {args.chain}")

    # Keep the first altloc for each atom name; 1L2Y has no alternate locations,
    # but this makes the extraction safe for related structures.
    seen_atoms = set()
    clean_atoms = []
    residues = {}
    for line in atoms:
        altloc = line[16:17]
        if altloc not in (" ", "A"):
            continue
        atom_key = (line[21:22], line[22:27], line[12:16])
        if atom_key in seen_atoms:
            continue
        seen_atoms.add(atom_key)
        clean_atoms.append(line)
        res_key = (line[21:22], line[22:27])
        if res_key not in residues:
            resname = line[17:20].strip().upper()
            if resname not in AA3_TO_1:
                raise SystemExit(f"Unsupported residue {resname!r} in {line!r}")
            residues[res_key] = AA3_TO_1[resname]

    ordered = sorted(residues.items(), key=lambda kv: (int(kv[0][1][:4]), kv[0][1][4:]))
    sequence = "".join(aa for _, aa in ordered)

    inputs = args.case_root / "inputs"
    inputs.mkdir(parents=True, exist_ok=True)
    out_pdb = inputs / "1L2Y-first-model.pdb"
    header = [
        "REMARK 999 EXTRACTED FROM PDB 1L2Y, FIRST NMR MODEL ONLY",
        "REMARK 999 SOURCE: RCSB PDB 1L2Y (38-model solution NMR ensemble)",
        "REMARK 999 THIS FILE IS THE PROTEINMPNN INPUT BACKBONE",
    ]
    out_pdb.write_text("\n".join(header + clean_atoms + ["TER", "END"]) + "\n", encoding="utf-8")

    fasta = inputs / "native.fasta"
    fasta.write_text(f">1L2Y_first_model|chain_{args.chain}|Trp-cage_TC5b\n{sequence}\n", encoding="utf-8")

    provenance = {
        "source_file": str(args.source),
        "source_sha256": sha256(args.source),
        "pdb_id": "1L2Y",
        "title": "NMR structure of Trp-cage miniprotein construct TC5b",
        "experimental_method": "solution NMR",
        "model_count": len(model_starts) if model_starts else 1,
        "selected_model": 1,
        "chain": args.chain,
        "residue_count": len(sequence),
        "atom_count": len(clean_atoms),
        "sequence": sequence,
        "extracted_pdb": str(out_pdb.relative_to(args.case_root)),
        "extracted_sha256": sha256(out_pdb),
    }
    (inputs / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(provenance, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
