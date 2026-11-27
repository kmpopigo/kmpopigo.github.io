from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import read_csv, save_figure


def main():
    data = read_csv("main_figures/figure_06/displayed_summary_statistics.csv")
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0))
    for ax, panel in zip(axes, ["a", "b"]):
        subset = data[data["panel"].eq(panel)]
        survival = subset[subset["metric"].eq("Survival")].set_index("group").loc[["Group 0", "Group 1"]]
        bars = ax.bar([0, 1], survival["estimate"], yerr=[survival["estimate"] - survival["lower_95ci"],
                       survival["upper_95ci"] - survival["estimate"]], capsize=4,
                      color=["#E76F51", "#4C9FC4"], width=0.58)
        for bar, row in zip(bars, survival.iterrows()):
            value = row[1]
            ax.text(bar.get_x() + bar.get_width() / 2, value["upper_95ci"] + 1.5,
                    f'{value["estimate"]:.1f}%', ha="center")
        hr = subset[subset["metric"].eq("Hazard ratio")].iloc[0]
        median = subset[subset["metric"].eq("Median survival")].iloc[0]
        ax.text(0.03, 0.97,
                f'HR: {hr["estimate"]:.2f} (95% CI {hr["lower_95ci"]:.2f}-{hr["upper_95ci"]:.2f})\n'
                f'Median survival: {median["estimate"]:.2f} years\n'
                f'(95% CI {median["lower_95ci"]:.2f}-{median["upper_95ci"]:.2f})',
                transform=ax.transAxes, va="top")
        ax.set_xticks([0, 1], ["Group 0", "Group 1"])
        ax.set(ylabel="Six-year survival (%)", ylim=(0, 100))
        ax.set_title(f"{panel}  Values printed in the published figure", loc="left", fontweight="bold")
    fig.suptitle("Summary-only reproduction; patient-level source records and original KM coordinates are not included",
                 fontsize=9, y=1.02)
    save_figure(fig, "figure_06_displayed_summary")


if __name__ == "__main__":
    main()
