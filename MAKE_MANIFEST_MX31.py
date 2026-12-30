"""Writes MX31_SHA256.csv for every file in this flat folder except the manifest itself and the local run.log."""
import csv, hashlib
from pathlib import Path
OUT = Path(__file__).resolve().parent
rows = [(p.name, hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_size) for p in sorted(OUT.iterdir())
        if p.is_file() and p.name not in ("MX31_SHA256.csv", "run.log") and not p.name.startswith(".")]   # MX V2.4: run.log is a local log, not shipped
with open(OUT / "MX31_SHA256.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["file", "sha256", "bytes"]); w.writerows(rows)
print(len(rows), "files hashed")
