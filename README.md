# Truck Fleet Dashboard

A small Flask app for tracking a truck fleet: status, mileage, fuel
efficiency, cargo utilization, upcoming maintenance, monthly collections
data captured from Excel, BI analysis, and automated monthly reconciliation.

## Features

**Fleet (truck master data)**
- REST API for truck data (`/api/trucks`, `/api/trucks/<id>`, `/api/stats`)
- Filter trucks by status (`active`, `maintenance`, `idle`)
- Fleet summary stats: counts by status, average mileage, average fuel
  efficiency, cargo utilization
- Maintenance alerts for trucks that are overdue or due within 14 days

**Collections & BI**
- Upload a monthly collections log as an `.xlsx` file (Date, Driver, Truck
  Reg, Tons Collected, Route) — captured into a local database
- BI dashboard: total tons/trips, tons by driver/truck/route, daily trend
  chart

**Monthly reconciliation**
- Automatically reconciles the collection log against the fleet master
  data, flagging:
  - `unknown_truck` — truck reg not in the fleet
  - `driver_mismatch` — driver differs from the truck's driver of record
  - `overload` — tons collected exceeds the truck's cargo capacity
  - `incomplete_record` — a required field is missing
  - `possible_duplicate` — an identical row appears more than once
- Runs automatically on the 1st of each month (while the app is running)
  for the month that just ended, via a background scheduler
- Can also be triggered on demand, and exported as an `.xlsx` report

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

Then open http://localhost:5000 — pages: `/` (fleet), `/collections`
(upload + BI), `/recon` (monthly reconciliation).

## Test

```bash
pytest
```

## Data

- `data/trucks.csv` — fleet master data (make/model/year, driver, status,
  mileage, fuel efficiency, cargo capacity/load, location, route,
  maintenance dates). `truck_id` holds the truck's registration plate
  (e.g. `GP 458-921`) — this is what recon matches collection records
  against, so it must match the "Truck Reg" values used in uploaded
  collection logs. Swap in your own CSV (same columns) for real fleet
  data.
- `data/collections_sample.xlsx` — sample monthly collections log you can
  upload on the Collections page to try the BI dashboard and recon (it
  includes a few intentionally bad rows to demonstrate flagging).
- `data/fleet.db` — SQLite database (auto-created on first run) storing
  captured collections and saved recon reports. Not committed to git.

## API

| Endpoint | Description |
|---|---|
| `GET /api/trucks` | List all trucks, optional `?status=` filter |
| `GET /api/trucks/<truck_id>` | Single truck detail |
| `GET /api/stats` | Fleet-wide summary and maintenance alerts |
| `POST /api/collections/upload` | Upload an `.xlsx` collections log (multipart field `file`) |
| `GET /api/collections` | List collection records, filter by `?year=&month=&driver=&truck_reg=&route=` |
| `GET /api/collections/summary` | BI summary (totals, by driver/truck/route, daily trend), filter by `?year=&month=` |
| `GET /api/recon/<year>/<month>` | Get the saved recon report, or a live preview if none is saved |
| `POST /api/recon/<year>/<month>/run` | Generate and save the recon report for that month |
| `GET /api/recon/<year>/<month>/export` | Download the recon report as `.xlsx` |
