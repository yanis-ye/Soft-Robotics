"""Render the material-parameter envelope for the probe diameters in the data table."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import LogFormatterMathtext

HERE = Path(__file__).resolve().parent
# Independent extrema from Dougan et al. and Budday et al.; SI units.
LENGTH_M = np.array([1.5 / 1400, 8.9 / 400])


def draw():
    with (HERE / "data/obaid2026_penetration_force.csv").open(encoding="utf-8-sig") as stream:
        rows = sorted(csv.DictReader(stream), key=lambda row: float(row["diameter_um"]), reverse=True)
    fig, ax = plt.subplots(figsize=(8.5, 5.65))
    fig.subplots_adjust(left=0.26, right=0.98, bottom=0.234, top=0.87)
    fig.suptitle("Relative toughness across probe sizes", x=0.04, y=0.96, ha="left", fontsize=17, weight="bold")
    ax.set_xscale("log")
    ax.axvline(1, color="#7c6751", lw=1.2, ls="--")
    ax.text(1.08, 8.6, r"$\Lambda=1$  ($R=\Gamma/\mu$)", color="#685642", fontsize=10, va="center")
    labels = ["1 mm radius (reference)"]
    ranges = [(0, LENGTH_M / 0.001, "#706878")]
    for i, row in enumerate(rows, start=1):
        diameter = float(row["diameter_um"])
        labels.append(f"{diameter:g} µm")
        color = "#166a76" if row["condition"].startswith("in vivo;") else "#a25a26"
        ranges.append((i, LENGTH_M / (diameter * 0.5e-6), color))
    for y, (low, high), color in ranges:
        ax.hlines(y, low, high, color=color, linewidth=3)
        ax.plot([low, high], [y, y], "|", color=color, ms=9, mew=1.8)
    ax.set_yticks(range(len(labels)), labels)
    ax.set_ylim(-0.65, 9)
    ax.set_xlim(0.2, 1e4)
    ax.xaxis.set_major_formatter(LogFormatterMathtext())
    ax.set_xlabel(r"Relative toughness, $\Lambda=\Gamma/(\mu R)$")
    ax.set_ylabel("Nominal wire diameter")
    ax.grid(axis="x", which="major", color="#d7dcdd", lw=0.7)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    colors = ["#166a76", "#a25a26"]
    handles = [Line2D([0], [0], lw=3, color=c) for c in colors]
    ax.legend(handles, ["In vivo group available", "Ex vivo only"], loc="lower right", frameon=False)
    fig.text(0.04, 0.033,
             "Bars span independent material estimates (Γ = 1.5–8.9 J/m², μ = 0.4–1.4 kPa).\n"
             "At Λ = 1 the radius equals the material length (1.07–22.25 mm). The physical transition depends on geometry.",
             fontsize=9, color="#475054")
    fig.savefig(HERE / "regime-map.png", dpi=180, bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)


if __name__ == "__main__":
    draw()
