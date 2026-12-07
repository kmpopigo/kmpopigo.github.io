import matplotlib.pyplot as plt
import numpy as np

from common import read_csv, save_figure


def main():
    control = read_csv("fig5b_control.csv")
    cross = read_csv("fig5d_comparisons.csv")
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 5.8), gridspec_kw={"width_ratios": [1.2, 1]})
    ax = axes[0]
    group_order = [
        f"{kind} control group {group}"
        for group in range(1, 6)
        for kind in ("Real", "Reconstructed")
    ]
    ordered = control.set_index("scenario").loc[group_order].reset_index().iloc[::-1].reset_index(drop=True)
    y = np.arange(len(ordered))
    colors = ["#E54C5E" if value.startswith("Reconstructed") else "#333333" for value in ordered["scenario"]]
    for index, row in ordered.iterrows():
        ax.plot([row["lower_95ci"], row["upper_95ci"]], [index, index], color=colors[index], linewidth=1.2)
        ax.scatter(row["hr"], index, s=28, color="#F2BA02", edgecolor="#666666", linewidth=0.4, zorder=3)
    ax.set_yticks(y, ordered["scenario"])
    ax.set(
        xlabel="Hazard ratio (experimental vs control for groups 1–4, control vs experimental for group 5)",
        xlim=(0, 1.10),
    )
    ax.set_title("b  Published control-arm reconstruction", loc="left", fontweight="bold")
    ax.grid(axis="x", color="#E8E8E8", linewidth=0.5)

    ax = axes[1]
    y = np.arange(len(cross))[::-1]
    for index, row in cross.iterrows():
        yy = y[index]
        ax.plot([row["original_lower_95ci"], row["original_upper_95ci"]], [yy + 0.12, yy + 0.12],
                color="#444444", linewidth=1.0)
        ax.scatter(row["original_hr"], yy + 0.12, color="#444444", s=28, label="Original" if index == 0 else None)
        ax.plot([row["reconstructed_lower_95ci"], row["reconstructed_upper_95ci"]], [yy - 0.12, yy - 0.12],
                color="#E54C5E", linewidth=1.0)
        ax.scatter(row["reconstructed_hr"], yy - 0.12, color="#E54C5E", s=28,
                   label="Reconstructed" if index == 0 else None)
    interventions = {"A": "Intervention 1", "B": "Intervention 2", "C": "Intervention 3", "D": "Intervention 4"}
    comparison_labels = [
        " vs ".join(interventions[label.strip()] for label in comparison.split("vs"))
        for comparison in cross["comparison"]
    ]
    ax.set_yticks(y, comparison_labels)
    ax.set(xlabel="Hazard ratio", xscale="log")
    ax.set_title("d  Cross-trial numerical comparisons", loc="left", fontweight="bold")
    ax.legend(frameon=False)
    ax.grid(axis="x", color="#E8E8E8", linewidth=0.5)
    fig.tight_layout(w_pad=3)
    save_figure(fig, "figure_05")


if __name__ == "__main__":
    main()
