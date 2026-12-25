const badgeMap = {
  CRITICAL: "bg-rose-950 text-rose-300 border-rose-800",
  HIGH: "bg-amber-950 text-amber-300 border-amber-800",
  MEDIUM: "bg-yellow-950 text-yellow-300 border-yellow-800",
  LOW: "bg-slate-800 text-slate-300 border-slate-700",
};

const kpisEl = document.querySelector("#kpis");
const findingsEl = document.querySelector("#findings");
const metaEl = document.querySelector("#meta");

function renderReport(report) {
  const s = report.summary || {};
  const cards = [
    ["Findings", s.findings_count ?? 0],
    ["Critical", s.critical ?? 0],
    ["High", s.high ?? 0],
    ["Medium", s.medium ?? 0],
  ];

  kpisEl.innerHTML = cards
    .map(
      ([label, val]) => `
      <div class="bg-slate-900 border border-slate-800 rounded-xl p-4">
        <div class="text-xs text-slate-400">${label}</div>
        <div class="text-2xl font-semibold mt-1">${val}</div>
      </div>`
    )
    .join("");

  metaEl.textContent = `Region: ${report.region || "n/a"} · ${report.generated_at || ""}`;

  const items = report.findings || [];
  if (!items.length) {
    findingsEl.innerHTML = `<div class="p-6 text-sm text-slate-400">No drift or policy findings detected.</div>`;
    return;
  }

  findingsEl.innerHTML = items
    .map(
      (f) => `
      <div class="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div class="space-y-1">
          <div class="flex items-center gap-2">
            <span class="text-xs px-2 py-0.5 rounded border ${badgeMap[f.severity] || badgeMap.LOW}">${f.severity}</span>
            <span class="text-xs font-mono text-slate-400">${f.kind}</span>
            <span class="text-xs font-mono text-sky-400">${f.resource_id}</span>
          </div>
          <p class="text-sm text-slate-200">${f.detail}</p>
        </div>
      </div>`
    )
    .join("");
}

async function loadDemo() {
  const res = await fetch("./sample-drift-report.json");
  renderReport(await res.json());
}

document.querySelector("#loadDemoBtn").addEventListener("click", loadDemo);
document.querySelector("#fileInput").addEventListener("change", async (e) => {
  const file = e.target.files?.[0];
  if (!file) return;
  renderReport(JSON.parse(await file.text()));
});

loadDemo();
