const form = document.getElementById("bench");
const workload = document.getElementById("workload");
const choices = document.getElementById("choices");
const rows = document.getElementById("bench-rows");
const message = document.getElementById("bench-message");
const button = document.getElementById("run");
const NAMES = { linear: "Linear search", binary: "Binary search", bubble: "Bubble sort", merge: "Merge sort",
  quick: "Quick sort", direct: "Direct aggregation", segment: "Segment tree", rebuild: "Rebuild sorted index" };
let chart;

function showChoices() {
  choices.replaceChildren(...workload.selectedOptions[0].dataset.algorithms.split(",").map((key) => {
    const label = document.createElement("label");
    const box = Object.assign(document.createElement("input"), { type: "checkbox", value: key, checked: true, className: "form-check-input me-1" });
    label.append(box, NAMES[key]);
    return label;
  }));
}

function cell(tr, value) { const td = tr.insertCell(); td.textContent = value; return td; }

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const selected = [...choices.querySelectorAll("input:checked")].map((i) => i.value);
  message.hidden = false;
  if (!selected.length) { message.textContent = "Select at least one algorithm."; return; }
  button.disabled = true;
  const results = [];
  rows.replaceChildren();
  try {
    for (const algorithm of selected) {
      message.textContent = `Running ${NAMES[algorithm]}…`;
      const response = await fetch("/api/benchmark", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": document.querySelector('meta[name="csrf-token"]').content },
        body: JSON.stringify({ workload: workload.value, algorithm, size: document.getElementById("size").value,
          repetitions: document.getElementById("reps").value }),
      });
      const r = await response.json();
      if (!response.ok) throw new Error(r.error);
      const tr = rows.insertRow();
      cell(tr, r.name);
      if (r.skipped) { cell(tr, r.skipped).colSpan = 8; continue; }
      [r.records.toLocaleString("en-IN"), r.build_ms.toFixed(3), r.operation_ms.toFixed(4), r.operations,
        r.total_ms.toFixed(3), r.memory_kb.toFixed(1), r.result_count.toLocaleString("en-IN"), r.complexity]
        .forEach((v) => cell(tr, v));
      results.push(r);
    }
    message.hidden = true;
    chart?.destroy();
    chart = new Chart(document.getElementById("bench-chart"), {
      type: "bar",
      data: { labels: results.map((r) => r.name), datasets: [
        { label: "Build (ms)", data: results.map((r) => r.build_ms), backgroundColor: "#E87945" },
        { label: "All operations (ms)", data: results.map((r) => r.total_ms - r.build_ms), backgroundColor: "#173F35" }] },
      options: { maintainAspectRatio: false, scales: { x: { stacked: true }, y: { stacked: true, title: { display: true, text: "milliseconds" } } } },
    });
  } catch (error) {
    message.textContent = error.message || "The benchmark failed.";
  } finally {
    button.disabled = false;
  }
});

workload.addEventListener("change", showChoices);
showChoices();
