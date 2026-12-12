"""The paper's structural numbers must be reproducible from the deposited PDBs."""
from pathlib import Path

import pytest

from scripts.geometry import kabsch_rmsd
from scripts.render_structure import (backbone_coords, ca_trace, parse_atoms,
                                      salt_bridges)

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def structures():
    native = parse_atoms(ROOT / "inputs" / "1L2Y-first-model.pdb")
    design = parse_atoms(ROOT / "inputs" / "mpnn_8.pdb")
    control = parse_atoms(ROOT / "inputs" / "native.esmfold.pdb")
    return native, design, control


def test_all_backbone_rmsd(structures):
    native, design, _ = structures
    native_backbone = backbone_coords(native)
    design_backbone = backbone_coords(design)
    assert native_backbone.shape == (80, 3)
    assert round(kabsch_rmsd(design_backbone, native_backbone), 4) == 0.7651


def test_native_salt_bridge(structures):
    native, _, _ = structures
    bridges = salt_bridges(native)
    assert len(bridges) == 1
    bridge = bridges[0]
    assert (bridge["acidic"], bridge["basic"]) == ("Asp9", "Arg16")
    assert bridge["min_distance_angstrom"] == 3.43
    assert bridge["charged_group_centroid_angstrom"] == 4.77
    assert bridge["meets_centroid_criterion"] is False


def test_design_has_no_salt_bridge(structures):
    _, design, _ = structures
    assert salt_bridges(design) == []
    assert salt_bridges(design, acidic_any_atom=True) == []


def test_native_control_is_closer_than_the_design(structures):
    native, design, control = structures
    native_ca, _, _ = ca_trace(native)
    design_ca, _, _ = ca_trace(design)
    control_ca, _, _ = ca_trace(control)
    assert round(kabsch_rmsd(control_ca, native_ca), 4) == 0.5115
    assert kabsch_rmsd(control_ca, native_ca) < kabsch_rmsd(design_ca, native_ca)
