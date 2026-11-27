from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CODE = ROOT / "code"


def run(script):
    print(f"\n==> python code/{script.relative_to(CODE).as_posix()}", flush=True)
    subprocess.run([sys.executable, str(script)], cwd=ROOT, check=True)


def main():
    run(CODE / "check_release.py")
    run(CODE / "validate_data.py")
    for number in range(1, 7):
        run(CODE / "main_figures" / f"figure_{number:02d}.py")
    print("\nPASS: all release checks and six main-figure scripts completed.")


if __name__ == "__main__":
    main()
