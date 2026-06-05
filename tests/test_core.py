"""Tests for the cleaning logic. Run with: pytest"""

from csvtidy.core import normalize_header, tidy_rows


def test_normalize_header_snake_cases_and_strips_symbols():
    assert normalize_header("  First Name ") == "first_name"
    assert normalize_header("E-mail!!") == "e_mail"
    assert normalize_header("Phone #") == "phone"
    assert normalize_header("") == "column"


def test_trims_whitespace_in_cells():
    rows = [{"Name ": "  Ada  ", "City": " Jakarta "}]
    cleaned, _ = tidy_rows(rows)
    assert cleaned == [{"name": "Ada", "city": "Jakarta"}]


def test_drops_exact_duplicate_rows():
    rows = [
        {"a": "1", "b": "x"},
        {"a": "1", "b": "x"},
        {"a": "2", "b": "y"},
    ]
    cleaned, report = tidy_rows(rows)
    assert len(cleaned) == 2
    assert report.duplicates_removed == 1


def test_drops_fully_empty_rows():
    rows = [{"a": "1"}, {"a": "  "}, {"a": ""}]
    cleaned, report = tidy_rows(rows)
    assert cleaned == [{"a": "1"}]
    assert report.empty_rows_removed == 2


def test_drops_columns_that_are_empty_everywhere():
    rows = [
        {"a": "1", "note": ""},
        {"a": "2", "note": ""},
    ]
    cleaned, report = tidy_rows(rows)
    assert cleaned == [{"a": "1"}, {"a": "2"}]
    assert report.empty_columns_removed == 1
    assert "note" not in report.headers


def test_duplicate_headers_get_unique_keys():
    rows = [{"Name": "Ada", "name": "Lovelace"}]
    cleaned, report = tidy_rows(rows)
    assert report.headers == ["name", "name_1"]
    assert cleaned[0]["name"] == "Ada"
    assert cleaned[0]["name_1"] == "Lovelace"


def test_empty_input_is_safe():
    cleaned, report = tidy_rows([])
    assert cleaned == []
    assert report.rows_in == 0
    assert report.rows_out == 0


def test_report_summary_is_readable():
    rows = [{"a": "1"}, {"a": "1"}]
    _, report = tidy_rows(rows)
    assert "rows in" in report.summary()
