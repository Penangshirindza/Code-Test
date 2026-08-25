# Truck Fleet Dashboard

A small Flask app for tracking a truck fleet: status, mileage, fuel
efficiency, cargo utilization, and upcoming maintenance.

## Features

- REST API for truck data (`/api/trucks`, `/api/trucks/<id>`, `/api/stats`)
- Filter trucks by status (`active`, `maintenance`, `idle`)
- Fleet summary stats: counts by status, average mileage, average fuel
  efficiency, cargo utilization
- Maintenance alerts for trucks that are overdue or due within 14 days
- Simple dashboard UI (table + summary cards)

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

Then open http://localhost:5000

## Test

```bash
pytest
```

## Data

Sample fleet data lives in `data/trucks.csv`. Each row is one truck with
its make/model/year, driver, status, mileage, fuel efficiency, cargo
capacity/load, current location, route, and maintenance dates. Swap in
your own CSV (same columns) to use real fleet data.

## API

| Endpoint | Description |
|---|---|
| `GET /api/trucks` | List all trucks, optional `?status=` filter |
| `GET /api/trucks/<truck_id>` | Single truck detail |
| `GET /api/stats` | Fleet-wide summary and maintenance alerts |
