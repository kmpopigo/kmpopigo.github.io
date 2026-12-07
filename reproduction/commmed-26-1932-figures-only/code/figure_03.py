import matplotlib.pyplot as plt
import numpy as np
from common import COMBO_ORDER, COLORS, read_csv, save_figure


def main():
    ranks = read_csv("fig3a_ranks.csv").sort_values("geometric_mean", ascending=False)
    boxes = read_csv("fig3bcd_boxes.csv")
    points = read_csv("fig3bcd_outliers.csv")
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.5))
    ax = axes[0, 0]
    left = np.zeros(len(ranks))
    for rank in range(1, 9):
        width = ranks[f"rank_{rank}"]
        ax.barh(ranks.constraint_combination, width, left=left, color=plt.cm.RdBu_r((rank - 1)/7), label=str(rank))
        left += width.to_numpy()
    ax.set_xlim(0, left.max())
    ax.set_xticks(np.linspace(0, left.max(), 5), ["0%", "25%", "50%", "75%", "100%"])
    ax.set_title("a  Weibull error ranks", loc="left", fontweight="bold")
    ax.legend(ncol=8, frameon=False, bbox_to_anchor=(0.5, -0.11), loc="upper center",
              title="Rank within each analysis (1 = lowest error)", columnspacing=0.85, handlelength=1)
    table = ax.table(cellText=[[f"{v:.4f}" for v in values] for values in
                     ranks[["geometric_mean", "arithmetic_mean", "q90"]].to_numpy()[::-1]],
                     colLabels=["Geometric\nmean", "Arithmetic\nmean", "90th\npercentile"],
                     bbox=[1.02, 0.01, 0.94, 1.1], cellLoc="center", edges="open")
    table.auto_set_font_size(False)
    table.set_fontsize(7.4)
    for ax, panel, label in zip([axes[0, 1], axes[1, 0], axes[1, 1]], "bcd",
                                ["Log HR error", "Median survival time error (months)", "Survival probability error"]):
        stats = []
        for combo in COMBO_ORDER:
            row = boxes.loc[(boxes.panel == panel) & (boxes.combo == combo)].iloc[0]
            f = points.loc[(points.panel == panel) & (points.combo == combo)]
            stats.append(dict(label=combo, fliers=np.repeat(f.value.to_numpy(), f["count"].to_numpy(dtype=int)),
                              **{k: row[k] for k in ["whislo", "q1", "med", "q3", "whishi"]}))
        bp = ax.bxp(stats, showfliers=True, patch_artist=True, widths=0.58,
                    flierprops=dict(marker=".", markersize=1.5, alpha=0.26),
                    medianprops=dict(color="black", linewidth=0.85))
        for patch, color in zip(bp["boxes"], COLORS):
            patch.set_facecolor(color)
            patch.set_alpha(0.65)
        ax.set_title(f"{panel}  {label}", loc="left", fontweight="bold")
        ax.axhline(0, color="#555555", linewidth=0.55, zorder=0)
        ax.grid(axis="y", color="#E8E8E8", linewidth=0.5)
        ax.set_axisbelow(True)
    fig.subplots_adjust(hspace=0.44, wspace=0.28, left=0.055, right=0.985, top=0.91, bottom=0.06)
    rect = axes[0, 0].get_position()
    axes[0, 0].set_position([rect.x0, rect.y0, rect.width * 0.51, rect.height])
    save_figure(fig, "figure_03")


if __name__ == "__main__":
    main()
