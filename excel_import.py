import datetime

from openpyxl import load_workbook

REQUIRED_COLUMNS = ["date", "driver", "truck reg", "tons collected", "route"]


class ExcelImportError(Exception):
    pass


def _normalize_header(value):
    return str(value).strip().lower() if value is not None else ""


def parse_collections_workbook(file_stream):
    """Parse an uploaded collections workbook into (records, row_errors).

    Expected columns (any order, case-insensitive): Date, Driver,
    Truck Reg, Tons Collected, Route.
    """
    wb = load_workbook(file_stream, data_only=True)
    ws = wb.active

    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        raise ExcelImportError("Workbook is empty")

    header = [_normalize_header(h) for h in rows[0]]
    missing = [col for col in REQUIRED_COLUMNS if col not in header]
    if missing:
        raise ExcelImportError(f"Missing required column(s): {', '.join(missing)}")

    col_index = {col: header.index(col) for col in REQUIRED_COLUMNS}

    records = []
    row_errors = []
    for row_num, row in enumerate(rows[1:], start=2):
        if row is None or all(v is None for v in row):
            continue
        try:
            date_val = row[col_index["date"]]
            driver = row[col_index["driver"]]
            truck_reg = row[col_index["truck reg"]]
            tons = row[col_index["tons collected"]]
            route = row[col_index["route"]]

            if None in (date_val, driver, truck_reg, tons, route):
                raise ValueError("one or more required fields are blank")

            if isinstance(date_val, datetime.datetime):
                date_str = date_val.date().isoformat()
            elif isinstance(date_val, datetime.date):
                date_str = date_val.isoformat()
            else:
                date_str = datetime.date.fromisoformat(str(date_val).strip()).isoformat()

            tons_val = float(tons)
            if tons_val <= 0:
                raise ValueError("tons collected must be greater than zero")

            records.append(
                {
                    "date": date_str,
                    "driver": str(driver).strip(),
                    "truck_reg": str(truck_reg).strip().upper(),
                    "tons_collected": tons_val,
                    "route": str(route).strip(),
                }
            )
        except (ValueError, TypeError) as exc:
            row_errors.append({"row": row_num, "error": str(exc)})

    return records, row_errors
