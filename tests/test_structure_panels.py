from pathlib import Path

import numpy as np
import pytest

from protein_modality_case.structure_panels import (contact_matrix, kabsch_align,
                                                    load_case)

ROOT = Path(__file__).resolve().parents[1]


def test_kabsch_fit_removes_rigid_motion():
    rng = np.random.default_rng(3)
    a = rng.normal(size=(15, 3))
    rotation, _ = np.linalg.qr(rng.normal(size=(3, 3)))
    if np.linalg.det(rotation) < 0:
        rotation[:, 0] *= -1
    moved = a @ rotation.T + np.array([4.0, -2.0, 7.5])
    aligned, rmsd = kabsch_align(moved, a)
    assert rmsd < 1e-10
    assert np.allclose(aligned, a, atol=1e-10)


def test_kabsch_fit_rejects_shape_mismatch():
    with pytest.raises(ValueError):
        kabsch_align(np.zeros((4, 3)), np.zeros((3, 3)))


def test_contact_matrix_is_symmetric_and_off_diagonal():
    rng = np.random.default_rng(11)
    coords = rng.normal(scale=4.0, size=(10, 3))
    matrix = contact_matrix(coords, cutoff=5.0)
    assert np.array_equal(matrix, matrix.T)
    assert not np.diag(matrix).any()


def test_traces_are_superposed_before_plotting():
    case = load_case(ROOT)
    for trace, published in ((case.design, case.rmsd_design),
                             (case.control, case.rmsd_control)):
        direct = float(np.sqrt(((trace - case.native) ** 2).sum(axis=1).mean()))
        assert direct == pytest.approx(published, abs=1e-9)


def test_counts_match_the_published_analysis():
    case = load_case(ROOT)
    assert case.counts == (70, 73, 3, 0)
    assert case.flips == [(2, 19), (5, 15), (10, 14)]
