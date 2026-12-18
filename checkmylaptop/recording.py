"""Bounded performance recordings, independent of the full diagnostic scan."""

import csv
import io
import math
import statistics
import time
from datetime import datetime, timezone
from threading import Event

from .counters import Query

NOTICE = (
    "Record local Windows performance counters and process names about once per second. "
    "No files, command lines or network addresses are inspected. Nothing is saved unless "
    "you export a report. Reproduce the slowdown while recording."
)
DURATIONS = (15, 30, 60, 120, 300)
METRICS = {
    "cpu_percent": "CPU (%)",
    "busiest_cpu_percent": "Busiest logical CPU (%)",
    "cpu_queue": "Threads waiting for CPU",
    "dpc_percent": "Deferred procedure calls (%)",
    "interrupt_percent": "Interrupts (%)",
    "available_mib": "Available RAM (MiB)",
    "commit_percent": "Commit limit used (%)",
    "nonpaged_mib": "Nonpaged pool (MiB)",
    "pages_input_s": "Pages read per second",
    "gpu_percent": "Busiest GPU engine (%)",
    "disk_read_mib_s": "Disk read (MiB/s)",
    "disk_write_mib_s": "Disk write (MiB/s)",
    "rx_mib_s": "Network receive (MiB/s)",
    "tx_mib_s": "Network send (MiB/s)",
}
PROCESS_METRICS = {
    "cpu_percent": "CPU (%)", "private_mib": "Private memory (MiB)",
    "read_mib_s": "I/O read (MiB/s)", "write_mib_s": "I/O write (MiB/s)",
    "handles": "Handles", "threads": "Threads",
}
DISK_METRICS = {
    "read_ms": "Read latency (ms)", "write_ms": "Write latency (ms)",
    "read_mib_s": "Read (MiB/s)", "write_mib_s": "Write (MiB/s)", "queue": "Average queue",
}


def simulate(i):
    """Deterministic workload with intermittent pressure and a sustained single-core limit."""
    busy = i % 15 in range(3, 13)
    wave = round(4 * math.sin(i / 2), 2)
    cores = {"0,0": round(96 + wave*0.8, 2) if busy else 28, "0,1": 42 + wave, "0,2": 22, "0,3": 18}
    read = 48 if busy else 2
    return {
        "logical_cpu_percent": cores, "busiest_cpu_percent": max(cores.values()),
        "cpu_percent": round(statistics.mean(cores.values()), 2),
        "dpc_percent": 1.3, "interrupt_percent": 0.7, "cpu_queue": 1,
        "available_mib": 1950 - i, "commit_percent": 74, "nonpaged_mib": 324,
        "pages_input_s": 12, "gpu_percent": 65 + wave, "gpu_engine": "3D",
        "rx_mib_s": 1.2, "tx_mib_s": 0.25, "disk_read_mib_s": read, "disk_write_mib_s": 2,
        "disks": [{"number": 0, "read_mib_s": read, "write_mib_s": 2,
                   "read_ms": 38 + wave if busy else 3, "write_ms": 2, "queue": 2 if busy else 0.1}],
        "processes": [
            {"name": "demo-render", "instances": 1, "cpu_percent": 24 if busy else 3,
             "read_mib_s": read, "write_mib_s": 1, "private_mib": 780 + i, "handles": 460, "threads": 16},
            {"name": "demo-browser", "instances": 6, "cpu_percent": 8, "read_mib_s": 0.1,
             "write_mib_s": 0.2, "private_mib": 1140, "handles": 1910, "threads": 80},
            {"name": "demo-player", "instances": 2, "cpu_percent": 4, "read_mib_s": 1.5,
             "write_mib_s": 0, "private_mib": 222, "handles": 364, "threads": 18},
            {"name": "demo-editor", "instances": 1, "cpu_percent": 1, "read_mib_s": 0,
             "write_mib_s": 0.6, "private_mib": 350, "handles": 201, "threads": 10},
        ],
    }


def record(seconds, *, allow=False, demo=False, stop=None, update=None):
    if not demo and not allow:
        raise PermissionError("Recording requires explicit consent.")
    if not isinstance(seconds, int) or not 3 <= seconds <= 300:
        raise ValueError("Choose between 3 and 300 seconds.")
    stop = stop or Event()
    rows = []
    error = None
    start_time = datetime.now(timezone.utc)
    if demo:
        for i in range(seconds):
            if update and stop.wait(0.08):
                break
            rows.append({"elapsed_s": i + 1, **simulate(i)})
            if update:
                update(rows[-1])
    else:
        try:
            with Query() as query:
                start_time = datetime.now(timezone.utc)
                start = time.monotonic()
                last = start
                while len(rows) < seconds:
                    if stop.wait(max(0, last + 1 - time.monotonic())):
                        break
                    last = time.monotonic()
                    row = query.sample()
                    if not any(key in row for key in METRICS) and not row["processes"]:
                        raise OSError("Windows returned no usable counters.")
                    rows.append({"elapsed_s": round(last - start, 3), **row})
                    if update:
                        update(rows[-1])
                    if time.monotonic() - start >= seconds:
                        break
        except OSError as exc:
            if not rows:
                raise
            error = str(exc)
    if not rows:
        raise InterruptedError("Stopped before the first sample.")
    return {
        "kind": "recording", "schema_version": 1, "demo": demo,
        "started_at": start_time.isoformat(), "requested_seconds": seconds,
        "stopped": stop.is_set(), "error": error, "samples": rows, **analyze(rows),
    }


def stats(rows, key):
    values = sorted(row[key] for row in rows if row.get(key) is not None)
    if not values:
        return None
    return dict(count=len(values), minimum=values[0], median=round(statistics.median(values), 3),
                p95=values[math.ceil(0.95 * len(values)) - 1], peak=values[-1])


def analyze(rows):
    metrics = {key: stats(rows, key) for key in METRICS}
    findings = []
    required = max(3, math.ceil(0.6 * len(rows)))

    def flag(title, hits, action):
        if hits >= required:
            findings.append({"title": title, "samples": hits, "action": action})

    def at_least(row, key, value):
        return row.get(key) is not None and row[key] >= value

    def repeated(key, threshold):
        return sum(at_least(r, key, threshold) for r in rows)

    flag("Sustained CPU load", repeated("cpu_percent", 90),
         "Review the CPU leaders and repeat the workload with one optional app closed.")
    flag("One or more logical CPUs were busy while overall CPU stayed below 70%",
         sum(at_least(r, "busiest_cpu_percent", 90) and r.get("cpu_percent", 100) < 70 for r in rows),
         "Compare logical CPU traces. A single busy thread can limit a task even with spare CPU capacity.")
    flag("High interrupt or deferred procedure time",
         sum(at_least(r, "dpc_percent", 10) or at_least(r, "interrupt_percent", 10) for r in rows),
         "Repeat the workload without optional peripherals. A driver trace is needed to identify the source.")
    flag("A GPU engine was near capacity", repeated("gpu_percent", 95),
         "Check the engine type in the timeline. Compare with a lower graphics or video workload.")
    flag("Little commit headroom", repeated("commit_percent", 90),
         "Review private memory and page-file settings before adding more work.")
    disks = {}
    for number in sorted({d["number"] for row in rows for d in row.get("disks", [])}):
        samples = [d for row in rows for d in row.get("disks", []) if d["number"] == number]
        disks[str(number)] = {key: stats(samples, key) for key in DISK_METRICS}
        for direction in ("read", "write"):
            flag(f"Disk {number} had slow {direction}s with queued work",
                 sum(at_least(d, direction + "_ms", 25) and at_least(d, "queue", 1) for d in samples),
                 "Compare with an idle recording. Check disk health separately before assuming a hardware fault.")
    peaks = {}
    for key in PROCESS_METRICS:
        by_name = {}
        for sample in rows:
            for proc in sample.get("processes", []):
                value = proc.get(key)
                if value and value > by_name.get(proc["name"], {}).get("peak", 0):
                    by_name[proc["name"]] = dict(name=proc["name"], peak=value, elapsed_s=sample["elapsed_s"])
        peaks[key] = sorted(by_name.values(), key=lambda r: -r["peak"])[:5]
    return {"metrics": metrics, "disks": disks, "process_peaks": peaks, "findings": findings}


def render_recording(report):
    rows = report["samples"]
    lines = ["CheckMyLaptop performance recording", f"Started (UTC): {report['started_at']}",
             f"{len(rows)} samples over {rows[-1]['elapsed_s']} seconds"]
    if report["demo"]:
        lines.append("DEMO · Simulated data")
    if report["stopped"]:
        lines.append("Recording stopped early.")
    if report["error"]:
        lines.append("Partial recording: " + report["error"])
    lines.extend(["", "What stood out"])
    if not report["findings"]:
        lines.append("No sustained pattern met the screening thresholds. Check coverage and short peaks below.")
    for finding in report["findings"]:
        lines.extend([f"  {finding['title']} ({finding['samples']}/{len(rows)} samples)",
                      f"    Next step: {finding['action']}"])

    def table(title, labels, values):
        lines.extend(["", title, f"  {'Measurement':<30} {'Low':>9} {'Median':>9} {'P95':>9} {'Peak':>9}  Samples"])
        for key, label in labels.items():
            entry = values[key]
            numbers = (" ".join(f"{entry[k]:9.2f}" for k in ("minimum", "median", "p95", "peak"))
                       + f"  {entry['count']}/{len(rows)}" if entry else "Unavailable")
            lines.append(f"  {label:<30} {numbers}")

    table("System measurements", METRICS, report["metrics"])
    for number, values in report["disks"].items():
        table(f"Disk {number} (latency uses active intervals only)", DISK_METRICS, values)
    if not report["disks"]:
        lines.append("Per-disk counters unavailable.")
    lines.extend(["", "Process groups by observed peak"])
    for key, label in PROCESS_METRICS.items():
        leaders = report["process_peaks"][key]
        lines.append("  " + label + ": " + (", ".join(
            f"{p['name']} {p['peak']:g} at {p['elapsed_s']:g}s" for p in leaders) or "No active readings"))
    lines.extend(["", "Process I/O includes file, device and network traffic. Shared symptoms do not prove a cause.",
                  "P95 is the 95th percentile of the available samples. A short recording can miss a slowdown."])
    return "\n".join(lines) + "\n"


def render_csv(report):
    """Long format keeps CPU and disk identities separate, even after a device disappears."""
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(["elapsed_s", "scope", "instance", "metric", "value", "demo"])
    for row in report["samples"]:
        def write(scope, instance, metrics):
            name = str(instance)
            if name.lstrip().startswith(("=", "+", "-", "@")) or any(c in name for c in "\r\n\t"):
                name = "'" + name
            for key, value in metrics.items():
                if isinstance(value, (int, float)):
                    writer.writerow([row["elapsed_s"], scope, name, key, value, report["demo"]])
        write("system", "all", {k: row.get(k) for k in METRICS})
        for cpu, value in row.get("logical_cpu_percent", {}).items():
            write("logical_cpu", cpu, {"cpu_percent": value})
        for disk in row.get("disks", []):
            write("disk", disk["number"], {k: disk.get(k) for k in DISK_METRICS})
        for proc in row.get("processes", []):
            write("process", proc["name"], proc)
    return output.getvalue()
