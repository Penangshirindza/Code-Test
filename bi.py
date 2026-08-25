from collections import defaultdict


def _ranked(totals):
    return sorted(
        [{"key": k, "tons": round(v, 2)} for k, v in totals.items()],
        key=lambda x: x["tons"],
        reverse=True,
    )


def summarize(records):
    total_tons = round(sum(r["tons_collected"] for r in records), 2)
    total_trips = len(records)

    by_driver = defaultdict(float)
    by_truck = defaultdict(float)
    by_route = defaultdict(float)
    by_date = defaultdict(float)

    for r in records:
        by_driver[r["driver"]] += r["tons_collected"]
        by_truck[r["truck_reg"]] += r["tons_collected"]
        by_route[r["route"]] += r["tons_collected"]
        by_date[r["date"]] += r["tons_collected"]

    return {
        "total_tons": total_tons,
        "total_trips": total_trips,
        "avg_tons_per_trip": round(total_tons / total_trips, 2) if total_trips else 0,
        "by_driver": _ranked(by_driver),
        "by_truck": _ranked(by_truck),
        "by_route": _ranked(by_route),
        "daily_trend": sorted(
            ({"date": k, "tons": round(v, 2)} for k, v in by_date.items()),
            key=lambda x: x["date"],
        ),
    }
