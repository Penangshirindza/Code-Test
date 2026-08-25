import io

import pytest
from openpyxl import Workbook

from excel_import import ExcelImportError, parse_collections_workbook


def _workbook(rows):
    wb = Workbook()
    ws = wb.active
    for row in rows:
        ws.append(row)
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer


def test_parses_valid_rows():
    wb = _workbook(
        [
            ["Date", "Driver", "Truck Reg", "Tons Collected", "Route"],
            ["2026-08-01", "Maria Gomez", "trk-1001", 12.5, "Dallas-Houston"],
            ["2026-08-02", "James Carter", "TRK-1002", 8, "Atlanta-Miami"],
        ]
    )
    records, errors = parse_collections_workbook(wb)
    assert errors == []
    assert len(records) == 2
    assert records[0] == {
        "date": "2026-08-01",
        "driver": "Maria Gomez",
        "truck_reg": "TRK-1001",
        "tons_collected": 12.5,
        "route": "Dallas-Houston",
    }


def test_missing_required_column_raises():
    wb = _workbook([["Date", "Driver", "Truck Reg", "Route"]])
    with pytest.raises(ExcelImportError):
        parse_collections_workbook(wb)


def test_empty_workbook_raises():
    wb = _workbook([])
    with pytest.raises(ExcelImportError):
        parse_collections_workbook(wb)


def test_blank_field_reported_as_row_error():
    wb = _workbook(
        [
            ["Date", "Driver", "Truck Reg", "Tons Collected", "Route"],
            ["2026-08-01", None, "TRK-1001", 12.5, "Dallas-Houston"],
        ]
    )
    records, errors = parse_collections_workbook(wb)
    assert records == []
    assert len(errors) == 1
    assert errors[0]["row"] == 2


def test_non_positive_tons_reported_as_row_error():
    wb = _workbook(
        [
            ["Date", "Driver", "Truck Reg", "Tons Collected", "Route"],
            ["2026-08-01", "Maria Gomez", "TRK-1001", 0, "Dallas-Houston"],
        ]
    )
    records, errors = parse_collections_workbook(wb)
    assert records == []
    assert len(errors) == 1


def test_blank_rows_are_skipped():
    wb = _workbook(
        [
            ["Date", "Driver", "Truck Reg", "Tons Collected", "Route"],
            [None, None, None, None, None],
            ["2026-08-01", "Maria Gomez", "TRK-1001", 12.5, "Dallas-Houston"],
        ]
    )
    records, errors = parse_collections_workbook(wb)
    assert len(records) == 1
    assert errors == []
