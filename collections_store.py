import datetime

from db import get_connection


def insert_collections(records, source_file=None):
    if not records:
        return 0
    now = datetime.datetime.utcnow().isoformat()
    conn = get_connection()
    conn.executemany(
        """INSERT INTO collections (date, driver, truck_reg, tons_collected, route, source_file, uploaded_at)
           VALUES (:date, :driver, :truck_reg, :tons_collected, :route, :source_file, :uploaded_at)""",
        [{**r, "source_file": source_file, "uploaded_at": now} for r in records],
    )
    conn.commit()
    conn.close()
    return len(records)


def get_collections(year=None, month=None, driver=None, truck_reg=None, route=None):
    query = "SELECT * FROM collections WHERE 1=1"
    params = []
    if year:
        query += " AND strftime('%Y', date) = ?"
        params.append(f"{int(year):04d}")
    if month:
        query += " AND strftime('%m', date) = ?"
        params.append(f"{int(month):02d}")
    if driver:
        query += " AND driver = ?"
        params.append(driver)
    if truck_reg:
        query += " AND truck_reg = ?"
        params.append(truck_reg.upper())
    if route:
        query += " AND route = ?"
        params.append(route)
    query += " ORDER BY date"

    conn = get_connection()
    rows = [dict(r) for r in conn.execute(query, params).fetchall()]
    conn.close()
    return rows
