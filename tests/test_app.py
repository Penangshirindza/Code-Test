import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import app
from fleet_data import build_stats, load_trucks, maintenance_status


def test_load_trucks_parses_types():
    trucks = load_trucks()
    assert len(trucks) == 15
    t = trucks[0]
    assert isinstance(t["mileage"], int)
    assert isinstance(t["fuel_efficiency_mpg"], float)
    assert 0 <= t["cargo_utilization_pct"] <= 100


def test_maintenance_status_overdue():
    assert maintenance_status("2020-01-01") == "overdue"


def test_maintenance_status_due_soon():
    today = datetime.date(2026, 8, 25)
    due = (today + datetime.timedelta(days=5)).isoformat()
    assert maintenance_status(due, today=today) == "due_soon"


def test_maintenance_status_ok():
    today = datetime.date(2026, 8, 25)
    due = (today + datetime.timedelta(days=90)).isoformat()
    assert maintenance_status(due, today=today) == "ok"


def test_build_stats_totals():
    trucks = load_trucks()
    stats = build_stats(trucks)
    assert stats["total_trucks"] == 15
    assert sum(stats["by_status"].values()) == 15
    assert stats["avg_mileage"] > 0


def test_api_trucks_endpoint():
    client = app.test_client()
    res = client.get("/api/trucks")
    assert res.status_code == 200
    assert len(res.get_json()) == 15


def test_api_trucks_status_filter():
    client = app.test_client()
    res = client.get("/api/trucks?status=maintenance")
    data = res.get_json()
    assert all(t["status"] == "maintenance" for t in data)


def test_api_truck_detail_not_found():
    client = app.test_client()
    res = client.get("/api/trucks/DOES-NOT-EXIST")
    assert res.status_code == 404


def test_api_stats_endpoint():
    client = app.test_client()
    res = client.get("/api/stats")
    assert res.status_code == 200
    body = res.get_json()
    assert "fleet_utilization_pct" in body
