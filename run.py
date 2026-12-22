# run.py
from pathlib import Path
import subprocess
import sys

BASE_DIR = Path(__file__).resolve().parent
VENV_DIR = BASE_DIR / ".venv"
VENV_PYTHON = VENV_DIR / "Scripts" / "python.exe"
APP_PATH = BASE_DIR / "src" / "time_tracker.py"

# Dependencies constant
DEPENDENCIES = ["pynput", "pygetwindow"]


def setup_venv():
    """Creates the .venv and installs dependencies if missing."""
    if not VENV_DIR.exists():
        print("Creating virtual environment (.venv)...")
        subprocess.run([sys.executable, "-m", "venv", str(VENV_DIR)], check=True)

    # Check if packages are installed by testing import
    check_code = "import pynput, pygetwindow"
    check = subprocess.run(
        [str(VENV_PYTHON), "-c", check_code],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    if check.returncode != 0:
        print(f"Installing dependencies ({', '.join(DEPENDENCIES)})...")
        subprocess.run(
            [str(VENV_PYTHON), "-m", "pip", "install", "--upgrade", "pip"],
            check=True,
        )
        subprocess.run(
            [str(VENV_PYTHON), "-m", "pip", "install"] + DEPENDENCIES,
            check=True,
        )
        print("Setup complete!\n")


def main():
    setup_venv()

    try:
        subprocess.run([str(VENV_PYTHON), str(APP_PATH)])
    except KeyboardInterrupt:
        # time_tracker.py prints the closing message
        pass


if __name__ == "__main__":
    main()