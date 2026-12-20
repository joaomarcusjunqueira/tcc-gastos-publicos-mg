"""Verify the public archive against the SHA-256 manifest."""
import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
with (ROOT / "manifesto_sha256.csv").open(encoding="utf-8", newline="") as f:
    entries = list(csv.DictReader(f))
failures = []
for row in entries:
    p = ROOT / row["arquivo"]
    if not p.is_file() or p.stat().st_size != int(row["bytes"]):
        failures.append(row["arquivo"])
    elif hashlib.sha256(p.read_bytes()).hexdigest() != row["sha256"]:
        failures.append(row["arquivo"])
if failures:
    raise SystemExit("Integrity failure: " + ", ".join(failures))
print(f"Verified {len(entries)} files.")
