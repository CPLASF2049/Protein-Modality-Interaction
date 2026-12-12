"""Layout guards for the paper figures: no text may collide or leave the canvas.

The figures are drawn with absolute coordinates, so a longer label or a font
fallback (Arial vs DejaVu) silently pushes text over a box edge or over another
label. These checks render each figure and measure the actual text extents.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.figure
import matplotlib.font_manager
import matplotlib.text
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "protein_modality_case"))

import make_design_panel  # noqa: E402
import make_fig3  # noqa: E402
import make_fig_b1  # noqa: E402
import make_plddt_rmsd  # noqa: E402

MODULES = [make_fig3, make_fig_b1, make_design_panel, make_plddt_rmsd]

AREA_EPS = 0.5      # pt^2
FRACTION_EPS = 0.08  # share of the smaller box

# The paper figures are typeset in Arial. A machine without it (the CI runner,
# for instance) falls back to DejaVu Sans; the invariant to enforce there is
# that every panel uses one family, not which family was available.
_FAMILIES = {font.name for font in matplotlib.font_manager.fontManager.ttflist}
EXPECTED_FAMILY = "Arial" if "Arial" in _FAMILIES else "DejaVu Sans"


def _visible_texts(fig):
    texts = [t for t in fig.findobj(matplotlib.text.Text) if t.get_visible() and t.get_text().strip()]
    return texts


def audit(fig) -> list[str]:
    """Return a list of layout problems for one rendered figure."""
    if not hasattr(fig.canvas, "get_renderer"):
        # pyplot replaces the canvas when the figure is closed; re-attach Agg.
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        FigureCanvasAgg(fig)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    problems: list[str] = []

    boxes = []
    for text in _visible_texts(fig):
        try:
            box = text.get_window_extent(renderer)
        except Exception:  # pragma: no cover - defensive
            continue
        if box.width <= 0 or box.height <= 0:
            continue
        boxes.append((text.get_text()[:40].replace("\n", "|"), box))

    for i, (label_a, a) in enumerate(boxes):
        for label_b, b in boxes[i + 1:]:
            overlap = matplotlib.transforms.Bbox.intersection(a, b)
            if overlap is None:
                continue
            area = overlap.width * overlap.height
            smaller = min(a.width * a.height, b.width * b.height)
            if area > AREA_EPS and area > FRACTION_EPS * smaller:
                problems.append(f"overlap: {label_a!r} / {label_b!r} ({area:.1f} pt2)")

    canvas = fig.bbox
    for label, box in boxes:
        if (box.x0 < canvas.x0 - 1 or box.y0 < canvas.y0 - 1
                or box.x1 > canvas.x1 + 1 or box.y1 > canvas.y1 + 1):
            problems.append(f"outside canvas: {label!r}")

    for text in _visible_texts(fig):
        families = {family.strip("'\"") for family in text.get_fontfamily()}
        if families - {EXPECTED_FAMILY}:
            problems.append(f"font {sorted(families)} on {text.get_text()[:40]!r}")

    return problems


@pytest.mark.parametrize("module", MODULES, ids=lambda m: m.__name__)
def test_figure_text_does_not_collide(module, monkeypatch):
    captured = []

    def fake_savefig(self, fname, **kwargs):
        if not any(existing is self for existing, _ in captured):
            captured.append((self, str(fname)))

    monkeypatch.setattr(matplotlib.figure.Figure, "savefig", fake_savefig)
    module.main()
    assert captured, f"{module.__name__} produced no figure"

    failures = []
    for fig, name in captured:
        for problem in audit(fig):
            failures.append(f"{Path(name).name}: {problem}")
    assert not failures, "\n".join(failures)
