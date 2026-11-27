from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import COLORS, COMBO_ORDER, OUTPUTS, read_csv, save_figure


def boxplot_panel(ax, data, value_column, title):
    values = [data.loc[data["constraint_combination"].eq(combo), value_column].dropna().to_numpy(float)
              for combo in COMBO_ORDER]
    bp = ax.boxplot(values, tick_labels=COMBO_ORDER, patch_artist=True, widths=0.58,
                    showfliers=True, flierprops={"marker": ".", "markersize": 1.2, "alpha": 0.18},
                    medianprops={"color": "#222222", "linewidth": 0.8},
                    boxprops={"linewidth": 0.6}, whiskerprops={"linewidth": 0.6}, capprops={"linewidth": 0.6})
    for patch, color in zip(bp["boxes"], COLORS):
        patch.set_facecolor(color)
        patch.set_alpha(0.55)
    means = [np.mean(np.abs(v)) for v in values]
    ax.scatter(range(1, len(values) + 1), [np.mean(v) for v in values], marker="D", s=18,
               facecolor="white", edgecolor="black", linewidth=0.6, zorder=4)
    ax.axhline(0, color="#666666", linewidth=0.5)
    ax.set_title(title, loc="left", fontweight="bold")
    ax.grid(axis="y", color="#E8E8E8", linewidth=0.5)
    ax.set_axisbelow(True)
    return pd.DataFrame({"constraint_combination": COMBO_ORDER, "n": [len(v) for v in values], "MAE": means})


def main():
    detail = read_csv("main_figures/figure_03/panel_a_analysis_errors.csv")
    summary = read_csv("main_figures/figure_03/panel_a_summary.csv")
    order = summary.sort_values("geometric_mean")["constraint_combination"].tolist()
    detail["rank"] = detail.groupby("analysis")["mean_weibull_error"].rank(method="first")
    matrix = np.full((len(order), int(summary["n"].max())), np.nan)
    for row_index, combo in enumerate(order):
        subset = detail[detail["constraint_combination"].eq(combo)].sort_values(["rank", "analysis"])
        matrix[row_index, :len(subset)] = subset["rank"].to_numpy()

    fig = plt.figure(figsize=(13.4, 10.2))
    grid = fig.add_gridspec(2, 2, width_ratios=[1.25, 1], height_ratios=[1.0, 1.15], hspace=0.35, wspace=0.28)
    ax = fig.add_subplot(grid[0, 0])
    image = ax.imshow(matrix, aspect="auto", interpolation="nearest", cmap="RdBu_r", vmin=1, vmax=8)
    ax.set_yticks(range(len(order)), order)
    ax.set_xticks([])
    ax.set_xlabel("Analyses ordered by within-analysis error rank")
    ax.set_title("a  Weibull-error ranks", loc="left", fontweight="bold")
    fig.colorbar(image, ax=ax, ticks=range(1, 9), label="Rank", shrink=0.75)
    ax = fig.add_subplot(grid[0, 1])
    ax.axis("off")
    table = ax.table(cellText=summary.set_index("constraint_combination").loc[order,
                     ["arithmetic_mean", "geometric_mean", "q90"]].round(4).values,
                     rowLabels=order, colLabels=["Arithmetic mean", "Geometric mean", "90th percentile"],
                     loc="center", cellLoc="center")
    table.scale(1, 1.5)
    ax.set_title("Weibull-error summaries", fontweight="bold")

    hr = read_csv("main_figures/figure_03/panel_b_log_hr_errors.csv")
    ax = fig.add_subplot(grid[1, 0])
    hr_summary = boxplot_panel(ax, hr, "signed_log_hr_error", "b  Log HR error")
    median = read_csv("main_figures/figure_03/panel_c_median_survival_errors.csv")
    ax = fig.add_subplot(grid[1, 1])
    median_summary = boxplot_panel(ax, median, "signed_median_survival_error_months", "c  Median survival time error")
    save_figure(fig, "figure_03_panels_a_to_c")

    rate = read_csv("main_figures/figure_03/panel_d_survival_rate_errors.csv")
    fig, ax = plt.subplots(figsize=(7.2, 5.0))
    rate_summary = boxplot_panel(ax, rate, "signed_survival_probability_error", "d  Survival rate error")
    save_figure(fig, "figure_03_panel_d")
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    pd.concat({"log_hr": hr_summary, "median_survival": median_summary, "survival_rate": rate_summary},
              names=["metric"]).reset_index(level=0).to_csv(OUTPUTS / "figure_03_error_summaries.csv", index=False)


if __name__ == "__main__":
    main()
