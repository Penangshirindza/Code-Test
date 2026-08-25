async function fetchJSON(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.error || `Request failed: ${url}`);
  }
  return res.json();
}

function currentYearMonth() {
  const now = new Date();
  return { year: now.getFullYear(), month: now.getMonth() + 1 };
}

function renderMeta(payload) {
  const meta = document.getElementById("recon-meta");
  if (payload.generated_at) {
    meta.textContent = `Saved report — generated ${payload.generated_at} (${payload.generated_by}).`;
  } else {
    meta.textContent = "Preview only — not yet saved. Click \"Run recon now\" to save it.";
  }
}

function renderStats(report) {
  const cards = [
    { label: "Total Trips", value: report.total_trips },
    { label: "Total Tons", value: report.total_tons.toLocaleString() },
    { label: "Flagged Records", value: report.flagged_count },
    { label: "Status", value: report.clean ? "Clean" : "Needs review" },
  ];
  document.getElementById("recon-stats").innerHTML = cards
    .map((c) => `<div class="stat-card"><div class="value">${c.value}</div><div class="label">${c.label}</div></div>`)
    .join("");
}

function renderTruckSummary(rows) {
  document.getElementById("truck-summary-body").innerHTML = rows
    .map(
      (t) => `<tr>
        <td>${t.truck_reg}</td>
        <td>${t.known_truck ? "yes" : "no"}</td>
        <td>${t.driver_on_file || "-"}</td>
        <td>${t.trips}</td>
        <td>${t.total_tons}</td>
        <td>${t.avg_tons_per_trip}</td>
        <td>${t.cargo_capacity_tons ?? "-"}</td>
        <td>${t.utilization_pct !== null ? t.utilization_pct + "%" : "-"}</td>
      </tr>`
    )
    .join("");
}

function renderFlagged(rows) {
  document.getElementById("flagged-table-body").innerHTML = rows
    .map(
      (r) => `<tr>
        <td>${r.date}</td><td>${r.driver}</td><td>${r.truck_reg}</td>
        <td>${r.tons_collected}</td><td>${r.route}</td>
        <td>${r.flags.map((f) => `<span class="status-badge maintenance">${f.replace("_", " ")}</span>`).join(" ")}</td>
      </tr>`
    )
    .join("");
}

function updateExportLink(year, month) {
  document.getElementById("export-recon").href = `/api/recon/${year}/${month}/export`;
}

async function loadRecon() {
  const year = document.getElementById("recon-year").value;
  const month = document.getElementById("recon-month").value;
  const payload = await fetchJSON(`/api/recon/${year}/${month}`);
  renderMeta(payload);
  renderStats(payload.report);
  renderTruckSummary(payload.report.truck_summary);
  renderFlagged(payload.report.flagged_records);
  updateExportLink(year, month);
}

async function runRecon() {
  const year = document.getElementById("recon-year").value;
  const month = document.getElementById("recon-month").value;
  const report = await fetchJSON(`/api/recon/${year}/${month}/run`, { method: "POST" });
  renderMeta({ generated_at: new Date().toISOString(), generated_by: "manual" });
  renderStats(report);
  renderTruckSummary(report.truck_summary);
  renderFlagged(report.flagged_records);
  updateExportLink(year, month);
}

function init() {
  const { year, month } = currentYearMonth();
  document.getElementById("recon-year").value = year;
  document.getElementById("recon-month").value = month;
  document.getElementById("load-recon").addEventListener("click", loadRecon);
  document.getElementById("run-recon").addEventListener("click", runRecon);
  updateExportLink(year, month);
  loadRecon();
}

init();
