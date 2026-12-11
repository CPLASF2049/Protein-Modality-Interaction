import numpy as np

from scripts.geometry import horn_rmsd, kabsch_rmsd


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



def test_horn_matches_kabsch_on_random_rotation():
    rng = np.random.default_rng(7)
    a = rng.normal(size=(12, 3))
    q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
    if np.linalg.det(q) < 0:
        q[:, 0] *= -1
    b = a @ q.T + np.array([2.0, -1.0, 0.5])
    assert abs(kabsch_rmsd(a, b) - horn_rmsd(a, b)) < 1e-6

