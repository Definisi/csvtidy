"""Command line wrapper around the pure cleaning logic."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from csvtidy.core import tidy_rows


def _read(path: Path, encoding: str) -> list[dict[str, str]]:
    # utf-8-sig strips a stray BOM that Excel loves to add.
    with path.open("r", newline="", encoding=encoding) as f:
        return list(csv.DictReader(f))


def _write(path: Path, rows: list[dict[str, str]], headers: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="csvtidy",
        description="Clean a messy CSV: snake_case headers, trim cells, drop empty rows/cols and duplicates.",
    )
    p.add_argument("input", type=Path, help="path to the messy CSV")
    p.add_argument(
        "-o", "--output", type=Path,
        help="where to write the cleaned CSV (default: stdout)",
    )
    p.add_argument(
        "--encoding", default="utf-8-sig",
        help="input encoding (default: utf-8-sig)",
    )
    p.add_argument("--keep-duplicates", action="store_true")
    p.add_argument("--keep-empty-rows", action="store_true")
    p.add_argument("--keep-empty-columns", action="store_true")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if not args.input.exists():
        print(f"csvtidy: file not found: {args.input}", file=sys.stderr)
        return 1

    rows = _read(args.input, args.encoding)
    cleaned, report = tidy_rows(
        rows,
        drop_duplicates=not args.keep_duplicates,
        drop_empty_rows=not args.keep_empty_rows,
        drop_empty_columns=not args.keep_empty_columns,
    )

    if args.output:
        _write(args.output, cleaned, report.headers)
        print(f"csvtidy: {report.summary()} -> {args.output}", file=sys.stderr)
    else:
        writer = csv.DictWriter(sys.stdout, fieldnames=report.headers)
        writer.writeheader()
        writer.writerows(cleaned)
        print(f"csvtidy: {report.summary()}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
