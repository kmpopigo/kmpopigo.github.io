from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import OUTPUTS, read_csv, save_figure


def main():
    km = read_csv("main_figures/figure_04/panel_a_km_coordinates.csv")
    hr = read_csv("main_figures/figure_04/panel_a_hazard_ratios.csv")
    hr["display_method"] = hr["method"].str.replace(r" \(NERC, seed 0\)$", "", regex=True)
    simulations = read_csv("main_figures/figure_04/panel_b_simulation_errors.csv")
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.6), gridspec_kw={"width_ratios": [1.15, 1]})
    ax = axes[0]
    method_colors = {"Original IPD": "#707070", "Half reconstruction": "#2D7DB8", "Full reconstruction": "#B81C2C"}
    for method in ["Original IPD", "Half reconstruction", "Full reconstruction"]:
        for arm in ["A", "B"]:
            subset = km[(km["method"].eq(method)) & (km["arm"].eq(arm))].sort_values("time_months")
            x = np.r_[0, subset["time_months"].to_numpy(float)]
            y = np.r_[1, subset["survival_probability"].to_numpy(float)]
            ax.step(x, y, where="post", color=method_colors[method],
                    alpha=1.0 if arm == "A" else 0.48, linewidth=1.0, label=f"{method} {arm}")
    ax.set(xlabel="Time (months)", ylabel="Survival probability", ylim=(0, 1.02))
    ax.legend(frameon=False, fontsize=7, ncol=2)
    ax.set_title("a  Original and reconstructed pooled KM curves", loc="left", fontweight="bold")
    annotations = []
    for method in ["Original IPD", "Full reconstruction"]:
        row = hr[hr["display_method"].eq(method)].iloc[0]
        annotations.append(f'{method}: {row["hr"]:.4f} (95% CI {row["lower_95ci"]:.4f}-{row["upper_95ci"]:.4f})')
    ax.text(0.03, 0.30, "HR, Group A versus Group B\n" + "\n".join(annotations), transform=ax.transAxes,
            fontsize=7.5, bbox={"facecolor": "white", "edgecolor": "#CCCCCC", "alpha": 0.9})

    ax = axes[1]
    methods = ["Exclusion", "Tierney", "KM-PoPiGo"]
    colors = {"Exclusion": "#FD8989", "Tierney": "#70B89B", "KM-PoPiGo": "#3D82C7"}
    positions, values, box_colors = [], [], []
    for mask_index, masked in enumerate([1, 3, 5]):
        for method_index, method in enumerate(methods):
            positions.append(mask_index * 4 + method_index + 1)
            values.append(simulations.loc[(simulations["masked_comparisons"].eq(masked)) &
                                          (simulations["method"].eq(method)), "absolute_log_hr_error"].to_numpy(float))
            box_colors.append(colors[method])
    bp = ax.boxplot(values, positions=positions, widths=0.66, patch_artist=True, showfliers=False,
                    medianprops={"color": "black", "linewidth": 0.8})
    for patch, color in zip(bp["boxes"], box_colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.72)
    for position, value, color in zip(positions, values, box_colors):
        ax.scatter(position, np.mean(value), marker="D", s=20, facecolor="white", edgecolor=color, zorder=4)
    ax.set_xticks([2, 6, 10], ["1 masked", "3 masked", "5 masked"])
    ax.set(xlabel="Masked comparisons per draw", ylabel="Absolute error of pooled log HR")
    ax.set_title("b  Missing-HR simulation", loc="left", fontweight="bold")
    ax.legend([plt.Rectangle((0, 0), 1, 1, facecolor=colors[m]) for m in methods], methods,
              frameon=False, loc="upper left")
    save_figure(fig, "figure_04_numerical_panels")
    summary = simulations.groupby(["masked_comparisons", "method"])["absolute_log_hr_error"].mean().rename("MAE").reset_index()
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    summary.to_csv(OUTPUTS / "figure_04_simulation_summary.csv", index=False)


if __name__ == "__main__":
    main()
