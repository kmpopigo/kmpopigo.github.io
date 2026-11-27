from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import COLORS, read_csv, save_figure


def main():
    support = read_csv("main_figures/figure_01/panel_a_method_support.csv")
    frequency = read_csv("main_figures/figure_01/panel_b_constraint_frequency.csv")
    order = ["N", "NE", "NR", "NC", "NER", "NEC", "NRC", "NERC"]
    methods = support["method"].drop_duplicates().tolist()

    fig = plt.figure(figsize=(11.5, 4.2))
    grid = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.4], wspace=0.32)
    ax = fig.add_subplot(grid[0, 0])
    matrix = (support.assign(
        method=support["method"].astype("category"),
        constraint_combination=support["constraint_combination"].astype("category"),
    ).pivot(index="method", columns="constraint_combination", values="supported")
     .reindex(index=methods, columns=order).astype(float))
    ax.imshow(matrix.to_numpy(), cmap=plt.matplotlib.colors.ListedColormap(["#D9D9D9", "#074481"]),
              vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(order)), order)
    ax.set_yticks(range(len(methods)), methods)
    ax.set_xlabel("Constraint combination")
    ax.set_title("a  Reported constraints supported by each method", loc="left", fontweight="bold")
    ax.set_yticks(np.arange(-0.5, len(methods), 1), minor=True)
    ax.set_xticks(np.arange(-0.5, len(order), 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.5)
    ax.tick_params(which="minor", bottom=False, left=False)

    ax = fig.add_subplot(grid[0, 1])
    frequency = frequency.set_index("combination").loc[order].reset_index()
    bars = ax.bar(order, frequency["exact_percent"], color=COLORS, width=0.68)
    for bar, percent, count in zip(bars, frequency["exact_percent"], frequency["exact_images"]):
        ax.text(bar.get_x() + bar.get_width() / 2, percent + 0.8,
                f"{percent:.1f}%\n({int(count)} images)", ha="center", va="bottom", fontsize=7)
    ax.set_ylim(0, 55)
    ax.set_ylabel("Images in Published KM Dataset (%)")
    ax.set_xlabel("Exact reported constraint combination")
    ax.set_title("b  Constraint frequency (981 images)", loc="left", fontweight="bold")
    ax.grid(axis="y", color="#E6E6E6", linewidth=0.6)
    ax.set_axisbelow(True)
    save_figure(fig, "figure_01_numerical_panels")


if __name__ == "__main__":
    main()
