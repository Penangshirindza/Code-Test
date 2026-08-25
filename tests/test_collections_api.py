import io

from openpyxl import Workbook

from app import app


def _xlsx_bytes(rows):
    wb = Workbook()
    ws = wb.active
    for row in rows:
        ws.append(row)
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer


def _upload(client, rows, filename="collections.xlsx"):
    return client.post(
        "/api/collections/upload",
        data={"file": (_xlsx_bytes(rows), filename)},
        content_type="multipart/form-data",
    )


def test_upload_valid_workbook_inserts_records():
    client = app.test_client()
    rows = [
        ["Date", "Driver", "Truck Reg", "Tons Collected", "Route"],
        ["2026-08-01", "Maria Gomez", "TRK-1001", 12.5, "Dallas-Houston"],
        ["2026-08-02", "James Carter", "TRK-1002", 8, "Atlanta-Miami"],
    ]
    res = _upload(client, rows)
    assert res.status_code == 200
    body = res.get_json()
    assert body["inserted"] == 2
    assert body["rows_skipped"] == 0


def test_upload_rejects_non_xlsx_file():
    client = app.test_client()
    res = client.post(
        "/api/collections/upload",
        data={"file": (io.BytesIO(b"not excel"), "collections.csv")},
        content_type="multipart/form-data",
    )
    assert res.status_code == 400


def test_upload_missing_file_returns_400():
    client = app.test_client()
    res = client.post("/api/collections/upload", data={}, content_type="multipart/form-data")
    assert res.status_code == 400


def test_collections_list_and_summary_after_upload():
    client = app.test_client()
    rows = [
        ["Date", "Driver", "Truck Reg", "Tons Collected", "Route"],
        ["2026-08-01", "Maria Gomez", "TRK-1001", 12.5, "Dallas-Houston"],
    ]
    _upload(client, rows)

    list_res = client.get("/api/collections?year=2026&month=8")
    assert list_res.status_code == 200
    assert len(list_res.get_json()) == 1

    summary_res = client.get("/api/collections/summary?year=2026&month=8")
    assert summary_res.status_code == 200
    summary = summary_res.get_json()
    assert summary["total_tons"] == 12.5
    assert summary["total_trips"] == 1


def test_recon_endpoint_generates_preview_when_not_saved():
    client = app.test_client()
    rows = [
        ["Date", "Driver", "Truck Reg", "Tons Collected", "Route"],
        ["2026-08-01", "Maria Gomez", "TRK-1001", 12.5, "Dallas-Houston"],
    ]
    _upload(client, rows)

    res = client.get("/api/recon/2026/8")
    assert res.status_code == 200
    body = res.get_json()
    assert body["generated_at"] is None
    assert body["report"]["total_trips"] == 1


def test_recon_run_endpoint_saves_report():
    client = app.test_client()
    rows = [
        ["Date", "Driver", "Truck Reg", "Tons Collected", "Route"],
        ["2026-08-01", "Maria Gomez", "TRK-1001", 12.5, "Dallas-Houston"],
    ]
    _upload(client, rows)

    run_res = client.post("/api/recon/2026/8/run")
    assert run_res.status_code == 200

    get_res = client.get("/api/recon/2026/8")
    body = get_res.get_json()
    assert body["generated_by"] == "manual"


def test_recon_export_returns_xlsx():
    client = app.test_client()
    rows = [
        ["Date", "Driver", "Truck Reg", "Tons Collected", "Route"],
        ["2026-08-01", "Maria Gomez", "TRK-1001", 12.5, "Dallas-Houston"],
    ]
    _upload(client, rows)

    res = client.get("/api/recon/2026/8/export")
    assert res.status_code == 200
    assert res.mimetype == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
