async function fetchJSON(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Request failed: ${url}`);
  return res.json();
}

function renderStats(stats) {
  const cards = [
    { label: "Total Trucks", value: stats.total_trucks },
    { label: "Active", value: stats.by_status.active || 0 },
    { label: "In Maintenance", value: stats.by_status.maintenance || 0 },
    { label: "Idle", value: stats.by_status.idle || 0 },
    { label: "Avg Mileage", value: stats.avg_mileage.toLocaleString() },
    { label: "Avg Fuel Efficiency (mpg)", value: stats.avg_fuel_efficiency_mpg },
    { label: "Fleet Cargo Utilization", value: `${stats.fleet_utilization_pct}%` },
  ];

  const container = document.getElementById("stats");
  container.innerHTML = cards
    .map(
      (c) => `
      <div class="stat-card">
        <div class="value">${c.value}</div>
        <div class="label">${c.label}</div>
      </div>`
    )
    .join("");
}

function renderAlerts(alerts) {
  const container = document.getElementById("alerts");
  if (!alerts.length) {
    container.innerHTML = "";
    return;
  }
  container.innerHTML = alerts
    .map(
      (a) => `
      <div class="alert-item ${a.urgency}">
        <strong>${a.truck_id}</strong> — maintenance ${
        a.urgency === "overdue" ? "overdue" : "due soon"
      } (next due ${a.next_maintenance_due})
      </div>`
    )
    .join("");
}

function renderTable(trucks) {
  const body = document.getElementById("truck-table-body");
  body.innerHTML = trucks
    .map(
      (t) => `
      <tr>
        <td>${t.truck_id}</td>
        <td>${t.make} ${t.model} (${t.year})</td>
        <td>${t.driver}</td>
        <td><span class="status-badge ${t.status}">${t.status}</span></td>
        <td>${Number(t.mileage).toLocaleString()}</td>
        <td>${t.fuel_efficiency_mpg}</td>
        <td>${t.cargo_utilization_pct}%</td>
        <td>${t.current_location}</td>
        <td>${t.next_maintenance_due}</td>
      </tr>`
    )
    .join("");
}

async function loadTrucks(status) {
  const url = status ? `/api/trucks?status=${encodeURIComponent(status)}` : "/api/trucks";
  const trucks = await fetchJSON(url);
  renderTable(trucks);
}

async function init() {
  const stats = await fetchJSON("/api/stats");
  renderStats(stats);
  renderAlerts(stats.maintenance_alerts);
  await loadTrucks("");

  document.getElementById("status-filter").addEventListener("change", (e) => {
    loadTrucks(e.target.value);
  });
}

init();
