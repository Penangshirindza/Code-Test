let charts = {};

async function fetchJSON(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.error || `Request failed: ${url}`);
  }
  return res.json();
}

function currentFilters() {
  const year = document.getElementById("year-filter").value;
  const month = document.getElementById("month-filter").value;
  const params = new URLSearchParams();
  if (year) params.set("year", year);
  if (month) params.set("month", month);
  return params.toString();
}

function renderStats(summary) {
  const cards = [
    { label: "Total Tons Collected", value: summary.total_tons.toLocaleString() },
    { label: "Total Trips", value: summary.total_trips },
    { label: "Avg Tons / Trip", value: summary.avg_tons_per_trip },
  ];
  document.getElementById("bi-stats").innerHTML = cards
    .map((c) => `<div class="stat-card"><div class="value">${c.value}</div><div class="label">${c.label}</div></div>`)
    .join("");
}

function renderBarChart(canvasId, label, rows) {
  const ctx = document.getElementById(canvasId);
  if (charts[canvasId]) charts[canvasId].destroy();
  charts[canvasId] = new Chart(ctx, {
    type: "bar",
    data: {
      labels: rows.map((r) => r.key),
      datasets: [{ label, data: rows.map((r) => r.tons), backgroundColor: "#38bdf8" }],
    },
    options: {
      plugins: { legend: { display: false }, title: { display: true, text: label, color: "#e2e8f0" } },
      scales: {
        x: { ticks: { color: "#94a3b8" }, grid: { color: "#334155" } },
        y: { ticks: { color: "#94a3b8" }, grid: { color: "#334155" } },
      },
    },
  });
}

function renderTrendChart(rows) {
  const ctx = document.getElementById("chart-trend");
  if (charts.trend) charts.trend.destroy();
  charts.trend = new Chart(ctx, {
    type: "line",
    data: {
      labels: rows.map((r) => r.date),
      datasets: [{ label: "Tons per day", data: rows.map((r) => r.tons), borderColor: "#38bdf8", tension: 0.2 }],
    },
    options: {
      plugins: { legend: { display: false }, title: { display: true, text: "Daily trend", color: "#e2e8f0" } },
      scales: {
        x: { ticks: { color: "#94a3b8" }, grid: { color: "#334155" } },
        y: { ticks: { color: "#94a3b8" }, grid: { color: "#334155" } },
      },
    },
  });
}

function renderTable(records) {
  document.getElementById("collections-table-body").innerHTML = records
    .map(
      (r) => `<tr>
        <td>${r.date}</td><td>${r.driver}</td><td>${r.truck_reg}</td>
        <td>${r.tons_collected}</td><td>${r.route}</td>
      </tr>`
    )
    .join("");
}

async function refresh() {
  const qs = currentFilters();
  const [summary, records] = await Promise.all([
    fetchJSON(`/api/collections/summary${qs ? "?" + qs : ""}`),
    fetchJSON(`/api/collections${qs ? "?" + qs : ""}`),
  ]);
  renderStats(summary);
  renderBarChart("chart-by-driver", "Tons by driver", summary.by_driver);
  renderBarChart("chart-by-truck", "Tons by truck", summary.by_truck);
  renderBarChart("chart-by-route", "Tons by route", summary.by_route);
  renderTrendChart(summary.daily_trend);
  renderTable(records);
}

async function handleUpload(e) {
  e.preventDefault();
  const fileInput = document.getElementById("file-input");
  const resultEl = document.getElementById("upload-result");
  if (!fileInput.files.length) return;

  const formData = new FormData();
  formData.append("file", fileInput.files[0]);

  resultEl.textContent = "Uploading...";
  try {
    const result = await fetchJSON("/api/collections/upload", { method: "POST", body: formData });
    resultEl.textContent = `Inserted ${result.inserted} record(s). ${result.rows_skipped} row(s) skipped.`;
    if (result.row_errors.length) {
      resultEl.textContent += " Errors: " + result.row_errors.map((e) => `row ${e.row}: ${e.error}`).join("; ");
    }
    fileInput.value = "";
    await refresh();
  } catch (err) {
    resultEl.textContent = `Upload failed: ${err.message}`;
  }
}

document.getElementById("upload-form").addEventListener("submit", handleUpload);
document.getElementById("apply-filter").addEventListener("click", refresh);

refresh();
