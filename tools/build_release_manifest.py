#!/usr/bin/env python3
"""Build the public release manifest without recursive self-hashing."""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "provenance_public" / "release_manifest.tsv"
EXCLUDED_NAMES = {".DS_Store"}


def main() -> None:
    paths = sorted(
        path
        for path in ROOT.rglob("*")
        if path.is_file()
        and path != MANIFEST
        and path.name not in EXCLUDED_NAMES
        and ".git" not in path.parts
        and "__pycache__" not in path.parts
    )
    with MANIFEST.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["relative_path", "sha256", "size_bytes"])
        for path in paths:
            writer.writerow(
                [
                    path.relative_to(ROOT).as_posix(),
                    hashlib.sha256(path.read_bytes()).hexdigest(),
                    path.stat().st_size,
                ]
            )
    print(f"wrote {len(paths)} entries to {MANIFEST.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
