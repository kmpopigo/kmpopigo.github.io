import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from common import read_csv, save_figure

NAMES = {"ikm": "iKM", "ipdfromkm": "IPDfromKM", "kmtoipd": "KMtoIPD"}
COLORS = {"ours": "#176344", "ikm": "#AC2461", "ipdfromkm": "#1756A3", "kmtoipd": "#A05700"}


def main():
    rows = read_csv("fig2_comparisons.csv")
    fig, ax = plt.subplots(figsize=(13, 8.3))
    x_text = ax.get_yaxis_transform()
    positions, labels = [], []
    yy = 0
    for combo, block in rows.groupby("combo", sort=False):
        middle = yy + (len(block) - 1) / 2
        if combo in ("NERC", "NRC", "NR", "NER"):
            ax.axhspan(yy - 0.47, yy + len(block) - 0.53, color="#E8F3EC", zorder=0)
        for offset, row in enumerate(block.itertuples()):
            y = yy + offset
            positions.append(y)
            labels.append(f"KM-PoPiGo ({combo}) vs {NAMES[row.method]} ({row.comparator_combination})")
            ax.annotate("", xy=(row.ours_mean, y), xytext=(row.comparator_mean, y),
                        arrowprops=dict(arrowstyle="-|>", color="#444444", lw=1.15, shrinkA=4, shrinkB=4))
            for value, sd, color, sign in [(row.ours_mean, row.ours_sd, COLORS["ours"], -1),
                                            (row.comparator_mean, row.comparator_sd, COLORS[row.method], 1)]:
                ax.scatter(value, y, s=48, facecolor=color if sign < 0 else "white",
                           edgecolor=color, linewidth=1.5, zorder=3)
                ax.annotate(f"{value:.4f} ({sd:.3f})", (value, y), xytext=(sign * 7, 0),
                            textcoords="offset points", va="center", ha="right" if sign < 0 else "left",
                            color=color, fontsize=8)
            ax.text(1.36, y, f"{row.reduction_percent:.1f}%", transform=x_text, ha="center", va="center")
            ax.text(1.51, y, f"{row.paired_t_pvalue:.3g}", transform=x_text, ha="center", va="center")
        first = block.iloc[0]
        ax.text(1.085, middle, f"{combo} ({first.prevalence_percent:.1f}%)", transform=x_text,
                ha="center", va="center", fontweight="bold")
        ax.text(1.23, middle, str(first.n), transform=x_text, ha="center", va="center")
        yy += len(block) + 0.32
    for x, label in [(1.085, "Exact\ncombination"), (1.23, "Paired\nimages"), (1.36, "MAE\nreduction"), (1.51, "Paired $p$")]:
        ax.text(x, -1, label, ha="center", va="center", transform=x_text, fontweight="bold")
    ax.set_yticks(positions, labels)
    ax.set_ylim(yy - 0.65, -1.45)
    ax.set_xlim(0, 0.12)
    ax.set_xlabel("Mean absolute log HR error (SD)")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    handles = [Line2D([], [], marker="o", linestyle="none", markeredgecolor=color,
                      markerfacecolor=color if method == "ours" else "white", markeredgewidth=1.5,
                      label=NAMES.get(method, "KM-PoPiGo")) for method, color in COLORS.items()]
    ax.legend(handles=handles, loc="upper left", ncol=4, frameon=False)
    fig.subplots_adjust(left=0.26, right=0.72, top=0.98, bottom=0.08)
    save_figure(fig, "figure_02")


if __name__ == "__main__":
    main()
