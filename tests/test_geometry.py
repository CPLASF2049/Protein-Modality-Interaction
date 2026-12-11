import numpy as np

from scripts.geometry import kabsch_rmsd


def test_identical_coordinates_have_zero_rmsd():
    a = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
    assert kabsch_rmsd(a, a) < 1e-10


def test_translation_and_rotation_invariance():
    a = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
    rotation = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    b = a @ rotation.T + np.array([5.0, -2.0, 3.0])
    assert abs(kabsch_rmsd(a, b)) < 1e-10


def test_known_displacement():
    a = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0]])
    b = np.array([[0.0, 0.0, 0.0], [2.0, 0.0, 0.0]])
    assert abs(kabsch_rmsd(a, b) - 0.5) < 1e-10


def test_rejects_shape_mismatch():
    try:
        kabsch_rmsd(np.zeros((4, 3)), np.zeros((3, 3)))
    except ValueError:
        return
    raise AssertionError("shape mismatch should raise")

