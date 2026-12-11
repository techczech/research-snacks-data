"""Write every expected table into OUT_DIR (called by check.py).

Usage: python3 reproduce.py OUT_DIR
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model  # noqa: E402
import cost_check  # noqa: E402

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
tables = model.tables()
tables.update(cost_check.tables())
for name, (header, rows) in tables.items():
    with open(out / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
print(f"wrote {len(tables)} tables")
