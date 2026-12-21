"""Plot OpenMC pipe geometry in the x–z and x–y planes for the Cardinal README.

Draws the same CSG boxes as pipe_model_no_tallies.py (dimensions in cm).
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle

PLOTS_DIR = Path(__file__).resolve().parents[1] / "plots"

# Print-friendly fills (same regions as the OpenMC model).
COLORS = {
    "Air (room)": "#ebebe6",
    "RAFM steel": "#737a9e",
    "PbLi coolant": "#339e7a",
}
EDGE = "#2b2b2b"
SOURCE_EDGE = "#b35c1e"

# Bounds matching pipe_model_no_tallies.py
ROOM = (-5.0, -5.0, -5.0, 40.0, 60.0, 30.0)  # xmin,ymin,zmin,xmax,ymax,zmax
PIPE = (0.0, 0.0, 0.0, 28.0, 50.0, 20.0)
LEFT = (4.0, 0.0, 4.0, 14.0, 50.0, 16.0)
RIGHT = (18.0, 0.0, 4.0, 26.0, 50.0, 16.0)
SOURCE = (29.0, 0.0, 0.0, 31.0, 50.0, 20.0)


def _rect(ax, x0: float, y0: float, x1: float, y1: float, facecolor: str, **kwargs) -> None:
    style = {"facecolor": facecolor, "edgecolor": EDGE, "linewidth": 0.8}
    style.update(kwargs)
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, **style))


def _style(ax, xlabel: str, ylabel: str, title: str) -> None:
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=11, pad=8)
    ax.grid(True, color="0.88", linewidth=0.6)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_color("0.45")
        spine.set_linewidth(0.8)


def plot_xz(ax) -> None:
    """Cross section looking along +y (mid-length)."""
    _rect(ax, ROOM[0], ROOM[2], ROOM[3], ROOM[5], COLORS["Air (room)"])
    _rect(ax, PIPE[0], PIPE[2], PIPE[3], PIPE[5], COLORS["RAFM steel"])
    _rect(ax, LEFT[0], LEFT[2], LEFT[3], LEFT[5], COLORS["PbLi coolant"])
    _rect(ax, RIGHT[0], RIGHT[2], RIGHT[3], RIGHT[5], COLORS["PbLi coolant"])
    _rect(
        ax,
        SOURCE[0],
        SOURCE[2],
        SOURCE[3],
        SOURCE[5],
        "none",
        linestyle="--",
        linewidth=1.5,
        edgecolor=SOURCE_EDGE,
        zorder=5,
    )
    ax.annotate(
        "14.1 MeV neutrons\n(toward −x)",
        xy=(30.0, 10.0),
        xytext=(33.5, 23.0),
        fontsize=8,
        color="#7a3e12",
        arrowprops=dict(arrowstyle="->", color=SOURCE_EDGE, lw=1.0),
    )
    ax.set_xlim(ROOM[0] - 1, ROOM[3] + 1)
    ax.set_ylim(ROOM[2] - 1, ROOM[5] + 1)
    _style(ax, "x [cm]", "z [cm]", "Cross section (x–z)")


def plot_xy(ax) -> None:
    """Plan view looking along −z (mid-height)."""
    _rect(ax, ROOM[0], ROOM[1], ROOM[3], ROOM[4], COLORS["Air (room)"])
    _rect(ax, PIPE[0], PIPE[1], PIPE[3], PIPE[4], COLORS["RAFM steel"])
    _rect(ax, LEFT[0], LEFT[1], LEFT[3], LEFT[4], COLORS["PbLi coolant"])
    _rect(ax, RIGHT[0], RIGHT[1], RIGHT[3], RIGHT[4], COLORS["PbLi coolant"])
    _rect(
        ax,
        SOURCE[0],
        SOURCE[1],
        SOURCE[3],
        SOURCE[4],
        "none",
        linestyle="--",
        linewidth=1.5,
        edgecolor=SOURCE_EDGE,
        zorder=5,
    )
    ax.annotate(
        "source",
        xy=(30.0, 50.0),
        xytext=(32.5, 55.0),
        fontsize=8,
        color="#7a3e12",
        arrowprops=dict(arrowstyle="->", color=SOURCE_EDGE, lw=1.0),
    )
    ax.set_xlim(ROOM[0] - 1, ROOM[3] + 1)
    ax.set_ylim(ROOM[1] - 1, ROOM[4] + 1)
    _style(ax, "x [cm]", "y [cm]", "Plan view (x–y)")


def main() -> None:
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.8), constrained_layout=True)
    plot_xz(axes[0])
    plot_xy(axes[1])

    handles = [
        Patch(facecolor=COLORS["Air (room)"], edgecolor=EDGE, label="Air (room)"),
        Patch(facecolor=COLORS["RAFM steel"], edgecolor=EDGE, label="RAFM steel"),
        Patch(facecolor=COLORS["PbLi coolant"], edgecolor=EDGE, label="PbLi coolant"),
        Patch(
            facecolor="none",
            edgecolor=SOURCE_EDGE,
            linestyle="--",
            linewidth=1.5,
            label="Neutron source",
        ),
    ]
    fig.legend(
        handles=handles,
        loc="lower center",
        ncol=4,
        frameon=True,
        fancybox=False,
        edgecolor="0.5",
        fontsize=9,
        bbox_to_anchor=(0.5, -0.08),
    )
    fig.suptitle(
        "OpenMC transport geometry — steel pipe with two PbLi channels",
        fontsize=12,
        fontweight="medium",
    )

    out = PLOTS_DIR / "openmc_geometry_xz_xy.png"
    fig.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
