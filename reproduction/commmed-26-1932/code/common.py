from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"
COMBO_ORDER = ["N", "NR", "NC", "NE", "NRC", "NER", "NEC", "NERC"]
COLORS = ["#006074", "#029497", "#92D4C1", "#ECD8A6", "#EF9C00", "#CD6600", "#BD3C00", "#AF1A0A"]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8,
    "axes.labelsize": 9,
    "axes.titlesize": 10,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def read_csv(relative):
    return pd.read_csv(DATA / relative)


def save_figure(fig, name):
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUTS / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(OUTPUTS / f"{name}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)
