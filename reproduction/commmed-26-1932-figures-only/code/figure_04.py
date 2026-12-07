import matplotlib.pyplot as plt
import numpy as np

from common import read_csv, save_figure


def main():
    km = read_csv("fig4a_pooled_curves.csv")
    boxes = read_csv("fig4b_boxes.csv")
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.7), gridspec_kw={"width_ratios": [1.15, 1]})
    ax = axes[0]
    zoom = ax.inset_axes([0.54, 0.43, 0.425, 0.32])
    palette = {"Original IPD": "#333333", "Half reconstruction": "#2875BF", "Full reconstruction": "#BD3043"}
    for method, color in palette.items():
        for arm in ["A", "B"]:
            sub = km[(km.method == method) & (km.arm == arm)].sort_values("time_months")
            x = np.r_[0, sub.time_months.to_numpy()]
            y = np.r_[1, sub.survival_probability.to_numpy()]
            for pane in (ax, zoom):
                pane.step(x, y, where="post", color=color, linestyle="-" if arm == "A" else "--",
                          linewidth=1, label=f"{method} {arm}")
    zoom.set_xlim(170, 250)
    visible = km.loc[km.time_months.between(167, 253), "survival_probability"]
    zoom.set_ylim(visible.min() - 0.012, visible.max() + 0.012)
    zoom.tick_params(labelsize=6)
    zoom.set_title("Months 170 to 250", fontsize=7, loc="left")
    ax.set(xlabel="Time (months)", ylabel="Survival probability", ylim=(0, 1.02))
    ax.legend(frameon=False, fontsize=7, ncol=2, loc="upper right")
    ax.set_title("a  Original and reconstructed pooled KM curves", loc="left", fontweight="bold")

    ax = axes[1]
    methods = ["Exclusion", "Tierney", "KM-PoPiGo"]
    colors = {"Exclusion": "#E8836B", "Tierney": "#63A27C", "KM-PoPiGo": "#347BB6"}
    stats, positions = [], []
    for i, masked in enumerate([1, 3, 5]):
        for j, method in enumerate(methods):
            row = boxes.loc[(boxes.masked == masked) & (boxes.method == method)].iloc[0]
            positions.append(4*i+j+1)
            stats.append({k: row[k] for k in ["whislo", "q1", "med", "q3", "whishi", "mean"]})
    bp = ax.bxp(stats, positions=positions, widths=0.67, patch_artist=True, showfliers=False,
                showmeans=True, meanprops=dict(marker="D", markersize=4.5, markerfacecolor="white",
                                                markeredgecolor="#303030"),
                medianprops=dict(color="black", linewidth=0.8))
    for patch, method in zip(bp["boxes"], methods*3):
        patch.set_facecolor(colors[method])
    ax.set_xticks([2, 6, 10], ["1 masked", "3 masked", "5 masked"])
    ax.set(xlabel="Masked comparisons per draw", ylabel="Absolute error of pooled log HR")
    ax.set_title("b  Missing-HR simulation", loc="left", fontweight="bold")
    ax.legend([plt.Rectangle((0, 0), 1, 1, facecolor=colors[m]) for m in methods], methods,
              frameon=False, loc="upper left")
    fig.tight_layout(w_pad=2)
    save_figure(fig, "figure_04")


if __name__ == "__main__":
    main()
