import datetime
import io
import json
from collections import defaultdict

from openpyxl import Workbook

from collections_store import get_collections
from db import get_connection
from fleet_data import trucks_by_id


def generate_monthly_recon(year, month):
    """Reconcile a month's collection records against the fleet master data.

    Flags per record:
      - unknown_truck: truck reg not found in the fleet master list
      - driver_mismatch: driver on the record differs from the truck's driver of record
      - overload: tons collected exceeds the truck's cargo capacity
      - incomplete_record: a required field is blank/invalid
      - possible_duplicate: an identical (date, truck, route, tons) row seen more than once
    """
    records = get_collections(year=year, month=month)
    fleet = trucks_by_id()

    flagged_records = []
    seen = set()
    per_truck = defaultdict(lambda: {"trips": 0, "tons": 0.0})

    for r in records:
        flags = []
        truck = fleet.get(r["truck_reg"])

        if truck is None:
            flags.append("unknown_truck")
        else:
            if truck["driver"].strip().lower() != r["driver"].strip().lower():
                flags.append("driver_mismatch")
            if r["tons_collected"] > truck["cargo_capacity_tons"]:
                flags.append("overload")

        if not r["driver"] or not r["truck_reg"] or not r["route"] or r["tons_collected"] <= 0:
            flags.append("incomplete_record")

        dup_key = (r["date"], r["truck_reg"], r["route"], r["tons_collected"])
        if dup_key in seen:
            flags.append("possible_duplicate")
        seen.add(dup_key)

        if flags:
            flagged_records.append({**r, "flags": flags})

        per_truck[r["truck_reg"]]["trips"] += 1
        per_truck[r["truck_reg"]]["tons"] += r["tons_collected"]

    truck_summary = []
    for truck_reg, agg in per_truck.items():
        truck = fleet.get(truck_reg)
        capacity = truck["cargo_capacity_tons"] if truck else None
        avg_per_trip = agg["tons"] / agg["trips"] if agg["trips"] else 0
        truck_summary.append(
            {
                "truck_reg": truck_reg,
                "known_truck": truck is not None,
                "driver_on_file": truck["driver"] if truck else None,
                "trips": agg["trips"],
                "total_tons": round(agg["tons"], 2),
                "avg_tons_per_trip": round(avg_per_trip, 2),
                "cargo_capacity_tons": capacity,
                "utilization_pct": round((avg_per_trip / capacity) * 100, 1) if capacity else None,
            }
        )
    truck_summary.sort(key=lambda x: x["total_tons"], reverse=True)

    total_tons = round(sum(r["tons_collected"] for r in records), 2)

    return {
        "year": year,
        "month": month,
        "total_trips": len(records),
        "total_tons": total_tons,
        "flagged_count": len(flagged_records),
        "clean": len(records) > 0 and len(flagged_records) == 0,
        "flagged_records": flagged_records,
        "truck_summary": truck_summary,
    }


def save_recon_report(year, month, report, generated_by="manual"):
    conn = get_connection()
    now = datetime.datetime.utcnow().isoformat()
    conn.execute(
        """INSERT INTO recon_reports (year, month, generated_at, generated_by, report_json)
           VALUES (?, ?, ?, ?, ?)
           ON CONFLICT(year, month) DO UPDATE SET
             generated_at = excluded.generated_at,
             generated_by = excluded.generated_by,
             report_json = excluded.report_json""",
        (year, month, now, generated_by, json.dumps(report)),
    )
    conn.commit()
    conn.close()


def get_saved_recon(year, month):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM recon_reports WHERE year = ? AND month = ?", (year, month)
    ).fetchone()
    conn.close()
    if row is None:
        return None
    return {
        "year": row["year"],
        "month": row["month"],
        "generated_at": row["generated_at"],
        "generated_by": row["generated_by"],
        "report": json.loads(row["report_json"]),
    }


def export_recon_to_excel(report):
    """Build an in-memory .xlsx workbook for a recon report and return its bytes."""
    wb = Workbook()

    summary_ws = wb.active
    summary_ws.title = "Summary"
    summary_ws.append(["Year", "Month", "Total Trips", "Total Tons", "Flagged Records"])
    summary_ws.append(
        [report["year"], report["month"], report["total_trips"], report["total_tons"], report["flagged_count"]]
    )

    truck_ws = wb.create_sheet("By Truck")
    truck_ws.append(
        ["Truck Reg", "Known Truck", "Driver On File", "Trips", "Total Tons", "Avg Tons/Trip", "Capacity (tons)", "Utilization %"]
    )
    for t in report["truck_summary"]:
        truck_ws.append(
            [
                t["truck_reg"],
                t["known_truck"],
                t["driver_on_file"],
                t["trips"],
                t["total_tons"],
                t["avg_tons_per_trip"],
                t["cargo_capacity_tons"],
                t["utilization_pct"],
            ]
        )

    flagged_ws = wb.create_sheet("Flagged Records")
    flagged_ws.append(["Date", "Driver", "Truck Reg", "Tons Collected", "Route", "Flags"])
    for r in report["flagged_records"]:
        flagged_ws.append(
            [r["date"], r["driver"], r["truck_reg"], r["tons_collected"], r["route"], ", ".join(r["flags"])]
        )

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
