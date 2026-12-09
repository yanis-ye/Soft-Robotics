"""Plot the accepted cycle summaries and free-trajectory predictions (no raw solver needed)."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def read_rows(filename):
    with (HERE / filename).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def make_figure():
    data = {(r["case"], int(r["cycle"])): r for r in read_rows("cycles.csv")}
    onset = next(r for r in read_rows("onset.csv") if r["case"] == "g2650-f")
    fig, axes = plt.subplots(1, 3, figsize=(12.3, 3.95))
    fig.subplots_adjust(left=.068, right=.986, bottom=.24, top=.76, wspace=.49)
    fig.suptitle("When a magnetic fibre first loads the wall", x=.028, ha="left", fontsize=18, weight="bold")
    colors = ["#167580", "#cf762b"]
    ax = axes[0]
    labels = ["Wide run: first cycle", "Wide run: cycles 2–4"]
    x = np.array([float(onset[k]) for k in ("free_cycle1_threshold_mm", "free_cycles2_4_threshold_mm")])
    for i, (val, label) in enumerate(zip(x, labels)):
        ax.plot([val], [1-i], "o", markersize=8, color=colors[i])
        ax.annotate(f"{val:.3f} mm", (val, 1-i), xytext=(0, 12), textcoords="offset points", ha="center")
    for gap in [2.65, 2.75]:
        ax.axvline(gap, color="#999999", ls=":", lw=1)
    ax.set_xlim(2.59, 2.78)
    ax.set_ylim(-.45, 1.65)
    ax.set_yticks([1, 0], ["Start-up", "Later"])
    ax.set_xticks([2.60, 2.65, 2.70, 2.75])
    ax.set_xlabel("Full radial gap (mm)")
    ax.set_title("A   Activation threshold", loc="left", fontsize=12, weight="bold")
    ax=axes[1]
    for case, color, label, marker in [("g2100-f",colors[0],"2.10 mm","o"),("g2650-f",colors[1],"2.65 mm","x")]:
        ax.plot([1,2,3,4], [100*float(data[case,i]["load_band_fraction"]) for i in range(1,5)],
                color=color, marker=marker, label=label)
    ax.set_xlabel("Drive cycle")
    ax.set_ylabel("Time with a wall load (%)")
    ax.set_xticks([1,2,3,4])
    ax.legend(frameon=False)
    ax.set_title("B   Duration of loading", loc="left", fontsize=12, weight="bold")
    ax = axes[2]
    steps = [2048,4096,8192,16384]
    cases = ["g2100-h","g2100-f","g2100-2f","g2100-4f"]
    for key,c,label in [("peak_outer_normal_N",colors[0],"Outer wall"),("peak_inner_normal_N",colors[1],"Inner wall")]:
        ax.plot(range(4), [1e3*float(data[case,1][key]) for case in cases],
                marker="o", lw=1.5, color=c, label=label)
    ax.set_xticks(range(4), [str(s) for s in steps], fontsize=9)
    ax.set_xlabel("Time steps per cycle")
    ax.set_ylabel("Start-up peak (mN)")
    ax.legend(frameon=False)
    ax.set_title("C   Peak sensitivity, 2.10 mm", loc="left", fontsize=12, weight="bold")
    for ax in axes:
        ax.spines[["top","right"]].set_visible(False)
        ax.grid(axis="y", alpha=.18)
    fig.text(.028, .04, "P0 Swing  ·  fixed mid-radius 6.5 mm  ·  18 mT, 3.5 Hz  ·  51 nodes  ·  50 µm numerical activation band  ·  A–B: 4096 steps/cycle", fontsize=9, color="#445761")
    fig.savefig(HERE / "wall-contact.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    make_figure()
