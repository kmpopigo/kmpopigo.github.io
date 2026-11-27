from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import COMBO_ORDER, DATA


def table(number):
    return pd.read_csv(DATA / "supplementary_tables" / f"Supplementary_Table_{number:02d}.csv")


def figure(number, filename):
    return pd.read_csv(DATA / "main_figures" / f"figure_{number:02d}" / filename)


def check_mae(data, value_column, expected):
    grouped = data.groupby("constraint_combination")[value_column].apply(
        lambda values: values.abs().mean()
    )
    for combination, target in expected.items():
        actual = grouped.loc[combination]
        if not np.isclose(actual, target, rtol=0, atol=5e-7):
            raise AssertionError(
                f"{value_column}, {combination}: expected {target}, observed {actual}"
            )


def main():
    expected_table_rows = {
        1: 8, 2: 4, 3: 9, 4: 5, 5: 12, 6: 10, 7: 8, 8: 15,
        9: 84, 10: 30, 11: 10, 12: 231, 13: 8, 14: 8, 15: 8,
        16: 9, 17: 168, 18: 256, 19: 16, 20: 39, 21: 9, 22: 300,
        23: 6, 24: 15, 25: 8, 26: 64, 27: 20,
    }
    catalog = pd.read_csv(DATA.parent / "metadata" / "table_catalog.csv")
    if len(catalog) != 27 or catalog["table"].tolist() != list(range(1, 28)):
        raise AssertionError("The table catalog must list final tables 1 through 27 exactly once.")
    for number, expected_rows in expected_table_rows.items():
        data = table(number)
        if len(data) != expected_rows:
            raise AssertionError(
                f"Supplementary Table {number}: expected {expected_rows} rows, found {len(data)}"
            )

    frequency = figure(1, "panel_b_constraint_frequency.csv")
    if int(frequency["exact_images"].sum()) != 981:
        raise AssertionError("Fig. 1b must contain exactly 981 published KM images.")
    if len(frequency) != 8:
        raise AssertionError("Fig. 1b must contain all eight constraint combinations.")

    if len(figure(2, "image_level_errors.csv")) != 5139:
        raise AssertionError("Fig. 2 must contain 5,139 image-level error records.")

    analysis = figure(3, "panel_a_analysis_errors.csv")
    if len(analysis) != 1848:
        raise AssertionError("Fig. 3a must contain 1,848 analysis-by-combination records.")
    hr = figure(3, "panel_b_log_hr_errors.csv")
    if len(hr) != 4000 or hr["curve_pair_id"].nunique() != 500:
        raise AssertionError("Fig. 3b must contain 500 curve pairs and 4,000 records.")
    check_mae(hr, "signed_log_hr_error", {
        "N": 0.123139, "NR": 0.097229, "NC": 0.101294, "NE": 0.036016,
        "NRC": 0.082974, "NER": 0.034941, "NEC": 0.026894, "NERC": 0.026410,
    })
    median = figure(3, "panel_c_median_survival_errors.csv")
    if len(median) != 6784 or median["curve_id"].nunique() != 848:
        raise AssertionError("Fig. 3c must contain 848 common-estimable curves and 6,784 records.")
    check_mae(median, "signed_median_survival_error_months", {
        "N": 0.280432, "NR": 0.391847, "NC": 0.374477, "NE": 0.288679,
        "NRC": 0.261124, "NER": 0.317952, "NEC": 0.527343, "NERC": 0.309568,
    })
    rate = figure(3, "panel_d_survival_rate_errors.csv")
    curve_time_points = rate[["curve_id", "time_years"]].drop_duplicates()
    if len(rate) != 38920 or rate["curve_id"].nunique() != 996 or len(curve_time_points) != 4865:
        raise AssertionError(
            "Fig. 3d must contain 996 curves, 4,865 curve-specific time points and 38,920 records."
        )
    check_mae(rate, "signed_survival_probability_error", {
        "N": 0.003559, "NR": 0.003792, "NC": 0.003866, "NE": 0.003558,
        "NRC": 0.004050, "NER": 0.003630, "NEC": 0.003557, "NERC": 0.003562,
    })

    if len(figure(4, "panel_b_simulation_errors.csv")) != 900:
        raise AssertionError("Fig. 4b must contain 900 long-format simulation records.")
    if len(figure(5, "panel_b_control_arm_hrs.csv")) != 10:
        raise AssertionError("Fig. 5b must contain ten control-arm HR records.")
    if len(figure(5, "panel_d_cross_trial_hrs.csv")) != 6:
        raise AssertionError("Fig. 5d must contain six cross-trial comparisons.")
    if len(figure(6, "displayed_summary_statistics.csv")) != 8:
        raise AssertionError("Fig. 6 must contain only the eight displayed summary values.")

    for number in [13, 14, 15]:
        if set(table(number)["constraint_combination"]) != set(COMBO_ORDER):
            raise AssertionError(f"Supplementary Table {number} has unexpected combinations.")

    print("PASS: all 27 Supplementary Tables and frozen main-figure numerical checks passed.")


if __name__ == "__main__":
    main()
