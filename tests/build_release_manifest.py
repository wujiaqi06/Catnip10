#!/usr/bin/env python3
"""Build the non-recursive SHA-256 manifest for the public candidate."""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "provenance_public" / "release_manifest.tsv"
EXCLUDED = {OUTPUT, ROOT / ".DS_Store"}


def main() -> None:
    records = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path in EXCLUDED or "__pycache__" in path.parts:
            continue
        records.append({
            "relative_path": path.relative_to(ROOT).as_posix(),
            "size_bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        })
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["relative_path", "size_bytes", "sha256"], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    main()
