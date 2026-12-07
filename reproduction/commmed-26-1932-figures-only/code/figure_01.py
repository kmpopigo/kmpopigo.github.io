import matplotlib.pyplot as plt
import numpy as np

from common import read_csv, save_figure


def main():
    support = read_csv("fig1a_support.csv")
    freq = read_csv("fig1b_images.csv").set_index("combination")
    order = ["N", "NE", "NR", "NC", "NER", "NEC", "NRC", "NERC"]
    methods = list(support.method.unique())
    matrix = support.pivot(index="method", columns="constraint_combination", values="supported").loc[methods, order]
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.2), gridspec_kw={"width_ratios": [1, 1.7]})
    ax = axes[0]
    ax.imshow(matrix.to_numpy(), cmap=plt.matplotlib.colors.ListedColormap(["#EFEFF0", "#245077"]),
              vmin=0, vmax=1, aspect="auto")
    ax.set_yticks(range(len(methods)), methods)
    ax.set_yticks(np.arange(-0.5, len(methods), 1), minor=True)
    ax.set_xticks(np.arange(-0.5, len(order), 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.5)
    ax.tick_params(which="minor", bottom=False, left=False)
    ax.set_title("a  Supported constraint combinations", loc="left", fontweight="bold")
    for i, values in enumerate(matrix.to_numpy()):
        for j, supported in enumerate(values):
            if supported:
                ax.text(j, i, "Yes", color="white", ha="center", va="center")
    ax = axes[1]
    x = np.arange(len(order))
    total = freq.exact_images.sum()
    for column, offset, color, label in [
        ("exact_images", -0.21, "#B55438", "Exact combination"),
        ("scenario_eligible_images", 0.21, "#436985", "Eligible for evaluation"),
    ]:
        counts = freq.loc[order, column].to_numpy()
        bars = ax.bar(x + offset, counts / total * 100, width=0.39, color=color, label=label)
        for bar, count in zip(bars, counts):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.2,
                    f"{bar.get_height():.1f}%\n({count})", ha="center", va="bottom", fontsize=6.5)
    ax.set_ylim(0, 116)
    ax.set_ylabel("Published KM images (%)")
    ax.set_title(f"b  Reporting frequency and eligibility ({total} images)", loc="left", fontweight="bold")
    ax.legend(loc="upper right", frameon=False, bbox_to_anchor=(1, 1.02))
    for ax in axes:
        ax.set_xticks(x, order)
        for tick in ax.get_xticklabels():
            tick.set_fontstyle("italic")
            if tick.get_text() in ("NERC", "NRC", "NEC"):
                tick.set_color("#00663E")
                tick.set_fontweight("bold")
    fig.tight_layout(w_pad=3)
    save_figure(fig, "figure_01")


if __name__ == "__main__":
    main()
