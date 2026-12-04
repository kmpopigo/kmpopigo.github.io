from pathlib import Path
import sys

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import OUTPUTS, read_csv, save_figure

METHOD_LABEL = {"ikm": "iKM", "ipdfromkm": "IPDfromKM", "kmtoipd": "KMtoIPD"}
COLORS = {"ours": "#287D6C", "ikm": "#9C7600", "ipdfromkm": "#3E6F8E", "kmtoipd": "#B84A32"}
OURS = "kmpopigo_absolute_log_hr_error"
CENSORING_BASE = {"NERC": "NER", "NRC": "NR", "NEC": "NE"}


def p_text(value):
    return "p < 0.001" if value < 0.001 else f"p = {value:.3f}"


def paired_images(data, combo, method):
    comparator = f"{method}_absolute_log_hr_error"
    ours = data.loc[data["constraint_combination"].eq(combo), ["image_id", OURS]]
    if combo in CENSORING_BASE:
        comparator_combo = CENSORING_BASE[combo]
        comparator_data = data.loc[
            data["constraint_combination"].eq(comparator_combo), ["image_id", comparator]
        ]
        paired = ours.merge(comparator_data, on="image_id", how="inner", validate="one_to_one")
    else:
        comparator_combo = combo
        comparator_data = data.loc[
            data["constraint_combination"].eq(combo), ["image_id", comparator]
        ]
        paired = ours.merge(comparator_data, on="image_id", how="inner", validate="one_to_one")
    paired = paired.dropna(subset=[OURS, comparator])
    return paired, comparator, comparator_combo


def main():
    data = read_csv("main_figures/figure_02/image_level_errors.csv")
    frequency = read_csv("main_figures/figure_01/panel_b_constraint_frequency.csv").set_index("combination")
    order = ["NERC", "NRC", "NR", "NER", "NC", "NEC", "NE", "N"]
    rows = []
    for combo in order:
        methods = ["kmtoipd"] if combo == "NC" else ["ikm", "ipdfromkm"]
        for method in methods:
            subset, comparator, comparator_combo = paired_images(data, combo, method)
            ours = subset[OURS].to_numpy(float)
            comparator_values = subset[comparator].to_numpy(float)
            rows.append({
                "combo": combo,
                "comparator_combination": comparator_combo,
                "method": method,
                "n": len(subset),
                "prevalence_percent": frequency.loc[combo, "exact_percent"],
                "ours_mean": ours.mean(),
                "ours_sd": ours.std(ddof=1),
                "comparator_mean": comparator_values.mean(),
                "comparator_sd": comparator_values.std(ddof=1),
                "reduction_percent": 100 * (comparator_values.mean() - ours.mean()) / comparator_values.mean(),
                "paired_t_pvalue": stats.ttest_rel(ours, comparator_values).pvalue,
            })
    if len(rows) != 15 or sum(row["combo"] == row["comparator_combination"] for row in rows) != 9:
        raise AssertionError("Fig. 2 requires nine matched-constraint and six additional-censoring comparisons")
    summary = pd.DataFrame(rows)
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    summary.to_csv(OUTPUTS / "figure_02_paired_summary.csv", index=False)

    y = 0.0
    for index, row in enumerate(rows):
        if index and rows[index - 1]["combo"] != row["combo"]:
            y += 0.52
        row["y"] = y
        y += 1.0
    fig, ax = plt.subplots(figsize=(12.5, 8.8))
    for index, row in enumerate(rows):
        yy = row["y"]
        if index == 0 or rows[index - 1]["combo"] != row["combo"]:
            group_rows = [r for r in rows if r["combo"] == row["combo"]]
            ax.axhspan(min(r["y"] for r in group_rows) - 0.48, max(r["y"] for r in group_rows) + 0.48,
                       color="#F3F6F5", zorder=0)
        ax.annotate("", xy=(row["ours_mean"], yy), xytext=(row["comparator_mean"], yy),
                    arrowprops={"arrowstyle": "-|>", "color": "black", "lw": 1.2})
        ax.scatter(row["comparator_mean"], yy, s=48, facecolor="white",
                   edgecolor=COLORS[row["method"]], linewidth=1.8, zorder=3)
        ax.text(1.03, yy, f'{row["reduction_percent"]:.1f}%', transform=ax.get_yaxis_transform(),
                va="center", fontsize=8)
        ax.text(1.18, yy, p_text(row["paired_t_pvalue"]), transform=ax.get_yaxis_transform(),
                va="center", fontsize=8)
        ax.scatter(row["ours_mean"], yy, s=55, color=COLORS["ours"], edgecolor="white", zorder=4)
        ax.text(row["ours_mean"], yy + 0.22, f'{row["ours_mean"]:.3f} ({row["ours_sd"]:.3f})',
                ha="center", va="top", fontsize=6.7, color=COLORS["ours"])
    labels = []
    for row in rows:
        comparison = f'KM-PoPiGo vs {METHOD_LABEL[row["method"]]}'
        constraint_label = row["combo"]
        if row["combo"] != row["comparator_combination"]:
            constraint_label += f' ({row["comparator_combination"]})'
        labels.append(f'{comparison}\n{constraint_label} ({row["prevalence_percent"]:.1f}%), {row["n"]} images')
    ax.set_yticks([row["y"] for row in rows], labels)
    ax.set_ylim(y - 0.25, -0.65)
    ax.set_xlim(0, 0.105)
    ax.set_xlabel("Mean absolute log HR error; values are mean (SD)")
    ax.text(1.03, -0.60, "Error reduction", transform=ax.get_yaxis_transform(), fontsize=8)
    ax.text(1.18, -0.60, "Paired test", transform=ax.get_yaxis_transform(), fontsize=8)
    ax.grid(axis="x", color="#DDDDDD", linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ["top", "right", "left"]:
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    handles = [Line2D([0], [0], marker="o", color="none", markerfacecolor=COLORS["ours"],
                      markersize=8, label="KM-PoPiGo")]
    handles += [Line2D([0], [0], marker="o", color="none", markerfacecolor="white",
                       markeredgecolor=COLORS[m], markersize=8, label=METHOD_LABEL[m]) for m in METHOD_LABEL]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0, 1.04), ncol=4, frameon=False)
    fig.subplots_adjust(left=0.25, right=0.81, top=0.92, bottom=0.09)
    save_figure(fig, "figure_02_hr_benchmark")


if __name__ == "__main__":
    main()
