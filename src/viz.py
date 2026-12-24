"""Plotting helpers shared by the notebooks."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

FIGURES_DIR = Path(__file__).resolve().parents[1] / "reports" / "figures"


def save_fig(name: str, fig: plt.Figure | None = None, dpi: int = 150) -> Path:
    """Save ``fig`` (default: the current figure) as ``reports/figures/<name>.png``."""
    fig = fig or plt.gcf()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    path = FIGURES_DIR / f"{name}.png"
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    return path
