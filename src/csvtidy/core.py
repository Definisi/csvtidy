"""Core cleaning logic. Kept pure (no file IO) so it is easy to test."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterable

Row = dict[str, str]

_SEP = re.compile(r"[^a-z0-9]+")


def normalize_header(name: str) -> str:
    """Turn a messy column name into a predictable snake_case key.

    "  First Name " -> "first_name", "E-mail!!" -> "e_mail".
    Any run of separators (spaces, hyphens, punctuation) collapses to one "_".
    """
    name = name.strip().lower()
    name = _SEP.sub("_", name)
    name = name.strip("_")
    return name or "column"


def _dedupe_headers(headers: list[str]) -> list[str]:
    seen: dict[str, int] = {}
    out: list[str] = []
    for h in headers:
        if h in seen:
            seen[h] += 1
            out.append(f"{h}_{seen[h]}")
        else:
            seen[h] = 0
            out.append(h)
    return out


@dataclass
class TidyReport:
    """What changed during a cleaning run, so the caller can trust the result."""

    rows_in: int = 0
    rows_out: int = 0
    duplicates_removed: int = 0
    empty_rows_removed: int = 0
    empty_columns_removed: int = 0
    headers: list[str] = field(default_factory=list)

    def summary(self) -> str:
        return (
            f"{self.rows_in} rows in, {self.rows_out} out "
            f"({self.duplicates_removed} dupes, {self.empty_rows_removed} empty rows, "
            f"{self.empty_columns_removed} empty cols removed)"
        )


def tidy_rows(
    rows: Iterable[Row],
    *,
    drop_duplicates: bool = True,
    drop_empty_rows: bool = True,
    drop_empty_columns: bool = True,
) -> tuple[list[Row], TidyReport]:
    """Clean a sequence of CSV rows and report what happened.

    Steps: normalize headers, trim every cell, drop empty rows, drop exact
    duplicate rows, then drop columns that are empty across every row.
    """
    rows = list(rows)
    report = TidyReport(rows_in=len(rows))

    if not rows:
        return [], report

    raw_headers = list(rows[0].keys())
    headers = _dedupe_headers([normalize_header(h) for h in raw_headers])
    rename = dict(zip(raw_headers, headers))

    cleaned: list[Row] = []
    seen: set[tuple[str, ...]] = set()

    for row in rows:
        new_row = {rename[k]: (v or "").strip() for k, v in row.items()}

        if drop_empty_rows and all(v == "" for v in new_row.values()):
            report.empty_rows_removed += 1
            continue

        if drop_duplicates:
            key = tuple(new_row[h] for h in headers)
            if key in seen:
                report.duplicates_removed += 1
                continue
            seen.add(key)

        cleaned.append(new_row)

    if drop_empty_columns and cleaned:
        empty_cols = [
            h for h in headers if all(row[h] == "" for row in cleaned)
        ]
        if empty_cols:
            report.empty_columns_removed = len(empty_cols)
            headers = [h for h in headers if h not in empty_cols]
            cleaned = [
                {h: row[h] for h in headers} for row in cleaned
            ]

    report.rows_out = len(cleaned)
    report.headers = headers
    return cleaned, report
