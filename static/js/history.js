const form = document.getElementById("history-form");
const message = document.getElementById("history-message");
const COLORS = ["#173F35", "#E87945", "#32835B", "#777C76", "#C75050", "#285B4D"];
let chart;

async function load() {
  const [id, from, to] = ["product", "from", "to"].map((x) => document.getElementById(x).value);
  if (!id) return;
  message.hidden = true;
  let data;
  try {
    const response = await fetch(`/api/history/${id}?` + new URLSearchParams({ from, to }));
    data = await response.json();
    if (!response.ok) throw new Error(data.error);
  } catch (error) {
    data = { rows: [], stats: {}, error: error.message || "Could not load the history." };
  }
  document.getElementById("s-min").textContent = rupees(data.stats.min);
  document.getElementById("s-max").textContent = rupees(data.stats.max);
  document.getElementById("s-avg").textContent = rupees(data.stats.average);
  message.textContent = data.error || "No price records in this date range.";
  message.hidden = data.rows.length > 0;

  const days = [...new Set(data.rows.map((r) => r.day))];
  const sellers = [...new Set(data.rows.map((r) => r.seller))];
  const datasets = sellers.map((seller, i) => {
    const byDay = new Map(data.rows.filter((r) => r.seller === seller).map((r) => [r.day, r.price]));
    return { label: seller, data: days.map((d) => byDay.get(d) ?? null), spanGaps: true,
      borderColor: COLORS[i % COLORS.length], backgroundColor: COLORS[i % COLORS.length], tension: 0.2, pointRadius: 2 };
  });
  chart?.destroy();
  chart = new Chart(document.getElementById("history-chart"), {
    type: "line", data: { labels: days, datasets },
    options: { maintainAspectRatio: false, scales: { y: { ticks: { callback: (v) => rupees(v) } } } },
  });
}

form.addEventListener("submit", (e) => { e.preventDefault(); load(); });
document.getElementById("product").addEventListener("change", load);
load();
