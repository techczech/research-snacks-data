"""Rebuild the tables this snack's page quotes; called by check.py. Offline: reads data/ only."""
from pathlib import Path
import runpy, sys
HERE = Path(__file__).resolve().parent
if __name__ == "__main__":
    sys.argv = [str(HERE / "analyse.py"), str(HERE.parent), sys.argv[1]]
    runpy.run_path(str(HERE / "analyse.py"), run_name="__main__")
