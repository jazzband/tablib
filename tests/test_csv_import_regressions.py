"""Focused CSV import regressions proposed for the Tablib test suite."""

import pytest

import tablib


@pytest.mark.parametrize(
    "text, expected",
    [
        ("1,Ann\n", [("1", "Ann")]),
        ("1,Ann\n2,Bob\n", [("1", "Ann"), ("2", "Bob")]),
        ("id,name\n1,Ann\n", [("id", "name"), ("1", "Ann")]),
    ],
)
def test_csv_without_headers_keeps_first_record(text, expected):
    data = tablib.import_set(text, format="csv", headers=False)
    assert data.headers is None
    assert list(data) == expected


def test_csv_skip_records_without_headers():
    data = tablib.import_set(
        "title\n\n1,Ann\n2,Bob\n",
        format="csv", headers=False, skip_lines=2,
    )
    assert data.headers is None
    assert list(data) == [("1", "Ann"), ("2", "Bob")]


def test_csv_keeps_empty_fields_but_drops_blank_records():
    data = tablib.import_set("a,b\n\n,\n1,2\n\n", format="csv")
    assert data.headers == ["a", "b"]
    assert list(data) == [("", ""), ("1", "2")]


def test_csv_pads_short_record_after_skipped_preamble():
    data = tablib.import_set(
        "junk\na,b,c\n1\n", format="csv", skip_lines=1,
    )
    assert data.headers == ["a", "b", "c"]
    assert list(data) == [("1", "", "")]
