"""Draw the numerical panels of the main figures from the supplied plot data."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "code"))
import matplotlib
matplotlib.use("Agg")
import figure_01
import figure_02
import figure_03
import figure_04
import figure_05

if __name__ == "__main__":
    for figure in (figure_01, figure_02, figure_03, figure_04, figure_05):
        figure.main()
        print(f"Saved {figure.__name__} as PDF and PNG.")
