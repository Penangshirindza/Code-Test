from bi import summarize


def _record(driver, truck_reg, tons, route, date):
    return {"date": date, "driver": driver, "truck_reg": truck_reg, "tons_collected": tons, "route": route}


def test_summarize_empty():
    summary = summarize([])
    assert summary["total_tons"] == 0
    assert summary["total_trips"] == 0
    assert summary["avg_tons_per_trip"] == 0
    assert summary["by_driver"] == []


def test_summarize_totals_and_ranking():
    records = [
        _record("Maria Gomez", "TRK-1001", 10, "Dallas-Houston", "2026-08-01"),
        _record("Maria Gomez", "TRK-1001", 5, "Dallas-Houston", "2026-08-02"),
        _record("James Carter", "TRK-1002", 20, "Atlanta-Miami", "2026-08-01"),
    ]
    summary = summarize(records)

    assert summary["total_tons"] == 35
    assert summary["total_trips"] == 3
    assert summary["avg_tons_per_trip"] == round(35 / 3, 2)

    assert summary["by_driver"][0] == {"key": "James Carter", "tons": 20}
    assert summary["by_driver"][1] == {"key": "Maria Gomez", "tons": 15}

    assert summary["by_truck"][0]["key"] == "TRK-1002"
    assert summary["by_route"][0]["key"] == "Atlanta-Miami"

    assert summary["daily_trend"] == [
        {"date": "2026-08-01", "tons": 30},
        {"date": "2026-08-02", "tons": 5},
    ]
