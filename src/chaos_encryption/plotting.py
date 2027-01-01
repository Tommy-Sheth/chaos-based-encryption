"""Shared figure style and output locations for the notebooks."""
import json
from pathlib import Path

import matplotlib.pyplot as plt


def repo_root():
    for d in [Path.cwd(), *Path.cwd().parents]:
        if (d / "pyproject.toml").exists():
            return d
    raise RuntimeError("run from inside the repository")


def use_style():
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 140, "savefig.bbox": "tight", "figure.constrained_layout.use": True,
        "axes.grid": True, "grid.alpha": 0.25, "axes.titlesize": 11, "axes.labelsize": 10,
        "font.family": "DejaVu Serif", "mathtext.fontset": "dejavuserif", "legend.frameon": False,
    })


def save(fig, name):
    path = repo_root() / "results" / "figures" / f"{name}.png"
    fig.savefig(path, metadata={"Software": None})


def record(name, values):
    """Store the numbers behind a figure or table as JSON."""
    path = repo_root() / "results" / "data" / f"{name}.json"
    path.write_text(json.dumps(values, indent=2, default=float) + "\n")
