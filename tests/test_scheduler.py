import datetime

from collections_store import insert_collections
from scheduler import run_previous_month_recon
from recon import get_saved_recon


def test_run_previous_month_recon_saves_report(monkeypatch):
    class FixedDate(datetime.date):
        @classmethod
        def today(cls):
            return cls(2026, 9, 15)

    monkeypatch.setattr(datetime, "date", FixedDate)

    insert_collections(
        [
            {
                "date": "2026-08-01",
                "driver": "Maria Gomez",
                "truck_reg": "TRK-1001",
                "tons_collected": 10,
                "route": "Dallas-Houston",
            }
        ]
    )

    report = run_previous_month_recon()

    assert report["year"] == 2026
    assert report["month"] == 8
    assert report["total_trips"] == 1

    saved = get_saved_recon(2026, 8)
    assert saved["generated_by"] == "auto"
