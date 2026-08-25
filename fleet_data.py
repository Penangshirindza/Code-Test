import csv
import datetime
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "trucks.csv"


def load_trucks():
    with open(DATA_FILE, newline="") as f:
        reader = csv.DictReader(f)
        trucks = list(reader)
    for t in trucks:
        t["year"] = int(t["year"])
        t["mileage"] = int(t["mileage"])
        t["fuel_efficiency_mpg"] = float(t["fuel_efficiency_mpg"])
        t["cargo_capacity_tons"] = float(t["cargo_capacity_tons"])
        t["cargo_current_tons"] = float(t["cargo_current_tons"])
        t["cargo_utilization_pct"] = round(
            (t["cargo_current_tons"] / t["cargo_capacity_tons"]) * 100, 1
        ) if t["cargo_capacity_tons"] else 0.0
    return trucks


def trucks_by_id():
    return {t["truck_id"]: t for t in load_trucks()}


def maintenance_status(next_due_str, today=None):
    today = today or datetime.date.today()
    due = datetime.date.fromisoformat(next_due_str)
    days_left = (due - today).days
    if days_left < 0:
        return "overdue"
    if days_left <= 14:
        return "due_soon"
    return "ok"


def build_stats(trucks):
    total = len(trucks)
    by_status = {}
    for t in trucks:
        by_status[t["status"]] = by_status.get(t["status"], 0) + 1

    avg_mileage = round(sum(t["mileage"] for t in trucks) / total, 1) if total else 0
    avg_efficiency = (
        round(sum(t["fuel_efficiency_mpg"] for t in trucks) / total, 2) if total else 0
    )
    total_capacity = sum(t["cargo_capacity_tons"] for t in trucks)
    total_current = sum(t["cargo_current_tons"] for t in trucks)
    fleet_utilization_pct = (
        round((total_current / total_capacity) * 100, 1) if total_capacity else 0
    )

    maintenance_alerts = [
        {
            "truck_id": t["truck_id"],
            "next_maintenance_due": t["next_maintenance_due"],
            "urgency": maintenance_status(t["next_maintenance_due"]),
        }
        for t in trucks
        if maintenance_status(t["next_maintenance_due"]) in ("overdue", "due_soon")
    ]

    return {
        "total_trucks": total,
        "by_status": by_status,
        "avg_mileage": avg_mileage,
        "avg_fuel_efficiency_mpg": avg_efficiency,
        "fleet_cargo_capacity_tons": total_capacity,
        "fleet_cargo_current_tons": total_current,
        "fleet_utilization_pct": fleet_utilization_pct,
        "maintenance_alerts": maintenance_alerts,
    }
