import os

from flask import Flask, jsonify, render_template, request, send_file

import bi
import fleet_data
import recon
from collections_store import get_collections, insert_collections
from db import init_db
from excel_import import ExcelImportError, parse_collections_workbook

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/collections")
def collections_page():
    return render_template("collections.html")


@app.route("/recon")
def recon_page():
    return render_template("recon.html")


# --- Fleet (truck master data) -------------------------------------------

@app.route("/api/trucks")
def api_trucks():
    trucks = fleet_data.load_trucks()
    status_filter = request.args.get("status")
    if status_filter:
        trucks = [t for t in trucks if t["status"] == status_filter]
    for t in trucks:
        t["maintenance_urgency"] = fleet_data.maintenance_status(t["next_maintenance_due"])
    return jsonify(trucks)


@app.route("/api/trucks/<truck_id>")
def api_truck_detail(truck_id):
    trucks = fleet_data.load_trucks()
    for t in trucks:
        if t["truck_id"] == truck_id:
            t["maintenance_urgency"] = fleet_data.maintenance_status(t["next_maintenance_due"])
            return jsonify(t)
    return jsonify({"error": "truck not found"}), 404


@app.route("/api/stats")
def api_stats():
    trucks = fleet_data.load_trucks()
    return jsonify(fleet_data.build_stats(trucks))


# --- Collections (Excel capture + BI) -------------------------------------

@app.route("/api/collections/upload", methods=["POST"])
def api_collections_upload():
    if "file" not in request.files:
        return jsonify({"error": "no file provided (expected form field 'file')"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "no file selected"}), 400
    if not file.filename.lower().endswith(".xlsx"):
        return jsonify({"error": "only .xlsx files are supported"}), 400

    try:
        records, row_errors = parse_collections_workbook(file.stream)
    except ExcelImportError as exc:
        return jsonify({"error": str(exc)}), 400

    inserted = insert_collections(records, source_file=file.filename)

    return jsonify(
        {
            "inserted": inserted,
            "row_errors": row_errors,
            "rows_skipped": len(row_errors),
        }
    )


@app.route("/api/collections")
def api_collections_list():
    records = get_collections(
        year=request.args.get("year"),
        month=request.args.get("month"),
        driver=request.args.get("driver"),
        truck_reg=request.args.get("truck_reg"),
        route=request.args.get("route"),
    )
    return jsonify(records)


@app.route("/api/collections/summary")
def api_collections_summary():
    records = get_collections(
        year=request.args.get("year"),
        month=request.args.get("month"),
    )
    return jsonify(bi.summarize(records))


# --- Monthly reconciliation ------------------------------------------------

@app.route("/api/recon/<int:year>/<int:month>")
def api_recon_get(year, month):
    saved = recon.get_saved_recon(year, month)
    if saved:
        return jsonify(saved)
    report = recon.generate_monthly_recon(year, month)
    return jsonify({"year": year, "month": month, "generated_at": None, "generated_by": None, "report": report})


@app.route("/api/recon/<int:year>/<int:month>/run", methods=["POST"])
def api_recon_run(year, month):
    report = recon.generate_monthly_recon(year, month)
    recon.save_recon_report(year, month, report, generated_by="manual")
    return jsonify(report)


@app.route("/api/recon/<int:year>/<int:month>/export")
def api_recon_export(year, month):
    saved = recon.get_saved_recon(year, month)
    report = saved["report"] if saved else recon.generate_monthly_recon(year, month)
    buffer = recon.export_recon_to_excel(report)
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"recon-{year:04d}-{month:02d}.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


init_db()

if __name__ == "__main__":
    # Avoid starting a second scheduler when the Flask reloader spawns a child process.
    if not app.debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        from scheduler import start_scheduler

        start_scheduler()

    app.run(debug=True, host="0.0.0.0", port=5000)
