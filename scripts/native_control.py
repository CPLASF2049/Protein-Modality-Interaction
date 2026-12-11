#!/usr/bin/env python3
"""Fold the native Trp-cage sequence with ESMFold and compare it to 1L2Y."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
import time
import urllib.error
import urllib.request
from pathlib import Path

from scripts.geometry import kabsch_rmsd, parse_ca

NATIVE = "NLYIQWLKDGGPSSGRPPPS"
ESMFOLD_URL = "https://api.esmatlas.com/foldSequence/v1/pdb/"


def fold(sequence: str, destination: Path, retries: int = 4, refold: bool = False) -> None:
    if not refold and destination.exists() and destination.stat().st_size > 0:
        return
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
            return
        except (urllib.error.URLError, TimeoutError) as exc:
            print(f"native fold failed (attempt {attempt}/{retries}): {exc}")
            if attempt < retries:
                time.sleep(5 * attempt)
    raise RuntimeError("native ESMFold request failed")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--refold", action="store_true", help="Ignore the cached native PDB and call ESMFold again.")
    args = parser.parse_args()
    root = args.root.resolve()
    native_structure = root / "inputs" / "native.esmfold.pdb"
    fold(NATIVE, native_structure, refold=args.refold)
    native_ca, _ = parse_ca(root / "inputs" / "1L2Y-first-model.pdb")
    folded_ca, folded_plddt = parse_ca(native_structure)
    if len(native_ca) != len(folded_ca):
        raise SystemExit(f"length mismatch: {len(native_ca)} vs {len(folded_ca)}")
    result = {
        "sequence": NATIVE,
        "source": "ESMFold public API",
        "folded_at": datetime.fromtimestamp(native_structure.stat().st_mtime, tz=timezone.utc).isoformat(),
        "structure": native_structure.relative_to(root).as_posix(),
        "ca_rmsd_to_1L2Y": round(kabsch_rmsd(folded_ca, native_ca), 4),
        "mean_plddt": round(float(folded_plddt.mean()), 4),
        "min_plddt": round(float(folded_plddt.min()), 2),
        "plddt_note": (
            "This pLDDT belongs to the ESMFold prediction for the native sequence. "
            "1L2Y itself is an NMR structure and has no pLDDT."
        ),
        "note": "This is the missing native-sequence control. It is the baseline for any design claim.",
    }
    out = root / "analysis" / "native-control.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
