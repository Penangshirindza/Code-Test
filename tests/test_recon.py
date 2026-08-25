from collections_store import insert_collections
from recon import generate_monthly_recon, get_saved_recon, save_recon_report

YEAR, MONTH = 2026, 8

# GP 458-921 -> Thabo Mokoena, cargo capacity 24 tons (see data/trucks.csv)
KNOWN_TRUCK = "GP 458-921"
KNOWN_DRIVER = "Thabo Mokoena"
KNOWN_CAPACITY = 24.0


def _rec(date, driver, truck_reg, tons, route):
    return {"date": date, "driver": driver, "truck_reg": truck_reg, "tons_collected": tons, "route": route}


def test_clean_record_is_not_flagged():
    insert_collections([_rec("2026-08-01", KNOWN_DRIVER, KNOWN_TRUCK, 10, "Johannesburg-Pretoria")])
    report = generate_monthly_recon(YEAR, MONTH)
    assert report["total_trips"] == 1
    assert report["flagged_count"] == 0
    assert report["clean"] is True


def test_unknown_truck_is_flagged():
    insert_collections([_rec("2026-08-01", "Nobody", "ZZ 000-000", 5, "Nowhere")])
    report = generate_monthly_recon(YEAR, MONTH)
    assert report["flagged_count"] == 1
    assert "unknown_truck" in report["flagged_records"][0]["flags"]


def test_driver_mismatch_is_flagged():
    insert_collections([_rec("2026-08-01", "Someone Else", KNOWN_TRUCK, 10, "Johannesburg-Pretoria")])
    report = generate_monthly_recon(YEAR, MONTH)
    assert "driver_mismatch" in report["flagged_records"][0]["flags"]


def test_overload_is_flagged():
    insert_collections([_rec("2026-08-01", KNOWN_DRIVER, KNOWN_TRUCK, KNOWN_CAPACITY + 5, "Johannesburg-Pretoria")])
    report = generate_monthly_recon(YEAR, MONTH)
    assert "overload" in report["flagged_records"][0]["flags"]


def test_incomplete_record_is_flagged():
    insert_collections([_rec("2026-08-01", KNOWN_DRIVER, KNOWN_TRUCK, 10, "")])
    report = generate_monthly_recon(YEAR, MONTH)
    assert "incomplete_record" in report["flagged_records"][0]["flags"]


def test_duplicate_is_flagged():
    row = _rec("2026-08-01", KNOWN_DRIVER, KNOWN_TRUCK, 10, "Johannesburg-Pretoria")
    insert_collections([row, dict(row)])
    report = generate_monthly_recon(YEAR, MONTH)
    assert report["total_trips"] == 2
    assert report["flagged_count"] == 1
    assert "possible_duplicate" in report["flagged_records"][0]["flags"]


def test_truck_summary_aggregates_totals():
    insert_collections(
        [
            _rec("2026-08-01", KNOWN_DRIVER, KNOWN_TRUCK, 10, "Johannesburg-Pretoria"),
            _rec("2026-08-02", KNOWN_DRIVER, KNOWN_TRUCK, 5, "Johannesburg-Pretoria"),
        ]
    )
    report = generate_monthly_recon(YEAR, MONTH)
    truck = next(t for t in report["truck_summary"] if t["truck_reg"] == KNOWN_TRUCK)
    assert truck["trips"] == 2
    assert truck["total_tons"] == 15
    assert truck["cargo_capacity_tons"] == KNOWN_CAPACITY


def test_records_outside_month_are_excluded():
    insert_collections([_rec("2026-07-15", KNOWN_DRIVER, KNOWN_TRUCK, 10, "Johannesburg-Pretoria")])
    report = generate_monthly_recon(YEAR, MONTH)
    assert report["total_trips"] == 0


def test_save_and_get_recon_report_roundtrip():
    insert_collections([_rec("2026-08-01", KNOWN_DRIVER, KNOWN_TRUCK, 10, "Johannesburg-Pretoria")])
    report = generate_monthly_recon(YEAR, MONTH)
    save_recon_report(YEAR, MONTH, report, generated_by="auto")

    saved = get_saved_recon(YEAR, MONTH)
    assert saved is not None
    assert saved["generated_by"] == "auto"
    assert saved["report"]["total_trips"] == 1

    # Re-saving the same year/month should overwrite, not duplicate.
    save_recon_report(YEAR, MONTH, report, generated_by="manual")
    saved_again = get_saved_recon(YEAR, MONTH)
    assert saved_again["generated_by"] == "manual"


def test_get_saved_recon_returns_none_when_absent():
    assert get_saved_recon(2099, 1) is None
