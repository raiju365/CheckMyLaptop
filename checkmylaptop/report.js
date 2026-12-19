"use strict";
const byId = id => document.getElementById(id);
const format = value => Number.isFinite(value)
  ? value.toLocaleString("en-US", {maximumFractionDigits: 3})
  : "N/A";

byId("print").onclick = () => window.print();

function health() {
  const items = [...byId("findings").children];
  const filter = byId("filter");
  filter.oninput = () => {
    const needle = filter.value.toLowerCase().trim();
    items.forEach(item => item.hidden = !item.textContent.toLowerCase().includes(needle));
    byId("empty").hidden = items.some(item => !item.hidden);
  };
  // A filtered screen must not silently omit a warning from the printed copy.
  window.addEventListener("beforeprint", () => {
    items.forEach(item => item.hidden = false);
    byId("empty").hidden = true;
  });
  window.addEventListener("afterprint", filter.oninput);
}

function timeline(data) {
  const {rows, metrics, disks, processes} = data;
  const metric = byId("metric"), sort = byId("sort"), seek = byId("seek");
  const plot = byId("plot"), peak = byId("peak");
  const traces = [];
  const last = rows[rows.length - 1].elapsed_s;
  let values, maximum, peakIndex, unit;
  byId("timeline").hidden = false;
  seek.max = rows.length - 1;
  seek.value = 0;

  function trace(label, read) {
    if (!rows.some(row => Number.isFinite(read(row)))) return;
    metric.add(new Option(label, traces.length));
    traces.push({label, read});
  }

  for (const [key, label] of Object.entries(metrics)) {
    trace(label, row => row[key]);
  }
  const diskIds = new Set(rows.flatMap(row => (row.disks || []).map(d => d.number)));
  for (const id of diskIds) {
    for (const [key, label] of Object.entries(disks)) {
      trace("Disk " + id + " · " + label, row => row.disks?.find(d => d.number === id)?.[key]);
    }
  }
  for (const id of new Set(rows.flatMap(row => Object.keys(row.logical_cpu_percent || {})))) {
    trace("Logical CPU " + id + " (%)", row => row.logical_cpu_percent?.[id]);
  }
  for (const [key, label] of Object.entries(processes)) sort.add(new Option(label, key));
  if (!traces.length) {
    // Windows may only supply per-process counters.
    trace("Tracked groups", row => (row.processes || []).length);
  }

  function draw() {
    const width = plot.clientWidth, height = plot.clientHeight;
    const ratio = window.devicePixelRatio || 1;
    plot.width = width * ratio;
    plot.height = height * ratio;
    const ctx = plot.getContext("2d");
    ctx.scale(ratio, ratio);
    const x = i => 6 + (width - 12) * rows[i].elapsed_s / last;
    const y = v => 14 + (height - 40) * (1 - v / maximum);
    ctx.font = "12px system-ui";
    ctx.fillStyle = "#526477";
    ctx.strokeStyle = "#d8e1e7";
    for (const v of [0, maximum / 2, maximum]) {
      ctx.beginPath();
      ctx.moveTo(6, y(v));
      ctx.lineTo(width - 6, y(v));
      ctx.stroke();
      ctx.fillText(format(v), 6, y(v) - 3);
    }
    ctx.fillText("0 s", 6, height - 4);
    ctx.textAlign = "right";
    ctx.fillText(format(last) + " s", width - 6, height - 4);
    ctx.strokeStyle = ctx.fillStyle = "#096758";
    ctx.lineWidth = 2;
    ctx.beginPath();
    values.forEach((v, i) => {
      if (!Number.isFinite(v)) return;
      if (Number.isFinite(values[i - 1])) ctx.lineTo(x(i), y(v));
      else ctx.moveTo(x(i), y(v));
      ctx.fillRect(x(i) - 1.5, y(v) - 1.5, 3, 3);
    });
    ctx.stroke();
    const i = Number(seek.value);
    ctx.fillStyle = "#bb480c";
    ctx.fillRect(x(i) - 1, 8, 2, height - 30);
    if (Number.isFinite(values[i])) {
      ctx.beginPath();
      ctx.arc(x(i), y(values[i]), 5, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function inspect() {
    const index = Number(seek.value);
    const row = rows[index];
    const reading = Number.isFinite(values[index]) ? format(values[index]) + unit : "No reading";
    const gpu = traces[metric.selectedIndex].label === metrics.gpu_percent && row.gpu_engine;
    byId("reading").textContent = format(row.elapsed_s) + " s · " + reading + (gpu ? " · " + gpu : "");
    seek.setAttribute("aria-valuetext", byId("reading").textContent);
    const key = sort.value;
    const list = byId("groups");
    list.replaceChildren();
    const groups = [...(row.processes || [])].sort((a, b) => (b[key] ?? -1) - (a[key] ?? -1));
    const scale = Math.max(0, ...groups.map(g => g[key] ?? 0)) || 1;
    for (const group of groups) {
      const line = document.createElement("div");
      line.className = "group";
      const name = document.createElement("span");
      name.textContent = group.name + (group.instances > 1 ? " × " + group.instances : "");
      const bar = document.createElement("meter");
      bar.setAttribute("aria-hidden", "true");
      bar.max = scale;
      bar.value = group[key] ?? 0;
      const value = document.createElement("strong");
      value.textContent = format(group[key]);
      line.append(name, bar, value);
      list.append(line);
    }
    byId("note").textContent = groups.length
      ? "Bars are relative to the largest reading in this sample. N/A means the counter was unavailable."
      : "No process groups were captured at this time.";
    draw();
  }

  function selectMetric(jump) {
    const trace = traces[metric.selectedIndex];
    unit = trace.label.match(/\(([^)]+)\)$/)?.[1] || "";
    if (unit && unit !== "%") unit = " " + unit;
    values = rows.map(trace.read);
    const sorted = values.filter(Number.isFinite).sort((a, b) => a - b);
    const n = sorted.length;
    maximum = unit === "%" ? 100 : sorted[n-1] || 1;
    peakIndex = values.indexOf(sorted[n-1]);
    byId("coverage").textContent = n + " of " + rows.length + " readings";
    const median = (sorted[Math.floor((n-1)/2)] + sorted[Math.floor(n/2)]) / 2;
    const stats = byId("stats");
    stats.replaceChildren();
    for (const [label, value] of [["Median", median], ["P95", sorted[Math.ceil(.95*n)-1]], ["Peak", sorted[n-1]]]) {
      const col = document.createElement("div");
      const title = document.createElement("small");
      title.textContent = label;
      const num = document.createElement("strong");
      num.textContent = format(value);
      col.append(title, num);
      stats.append(col);
    }
    if (jump) seek.value = peakIndex;
    inspect();
  }

  plot.onclick = event => {
    const at = (event.offsetX - 6) / Math.max(plot.clientWidth - 12, 1) * last;
    const offsets = rows.map(row => Math.abs(row.elapsed_s - at));
    seek.value = offsets.indexOf(Math.min(...offsets));
    inspect();
  };
  peak.onclick = () => { seek.value = peakIndex; inspect(); };
  metric.onchange = () => selectMetric(false);
  seek.oninput = sort.onchange = inspect;
  const busiest = traces.findIndex(t => t.label === metrics.busiest_cpu_percent);
  if (busiest >= 0) metric.selectedIndex = busiest;
  selectMetric(true);
  window.addEventListener("resize", draw);
  window.addEventListener("beforeprint", draw);
  window.addEventListener("afterprint", draw);
}

if (byId("capture")) timeline(JSON.parse(byId("capture").textContent));
else health();
