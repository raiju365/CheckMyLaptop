"""Compare system measurements from local recorder JSON, without starting a scan."""

import json
import math
from pathlib import Path

from .recording import METRICS, stats

MAX_BYTES = 32 * 1024**2


def read_recording(path: Path):
    with path.open("rb") as stream:
        content = stream.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise ValueError("Choose a JSON recording smaller than 32 MiB.")
    try:
        data = json.loads(content)
    except (ValueError, RecursionError) as exc:
        raise ValueError("Cannot read the recording. Choose a valid JSON file.") from exc
    if (not isinstance(data, dict) or data.get("kind") != "recording"
            or data.get("schema_version") != 1 or type(data.get("demo")) is not bool
            or not isinstance(data.get("samples"), list) or not 1 <= len(data["samples"]) <= 300):
        raise ValueError("Choose a CheckMyLaptop performance recording, not a diagnostic scan.")
    previous = 0
    for row in data["samples"]:
        if not isinstance(row, dict):
            raise ValueError("Invalid recording sample.")
        for key in (*METRICS, "elapsed_s"):
            value = row.get(key)
            if value is None and key != "elapsed_s":
                continue
            maximum = 100 if key.endswith("_percent") else 1e15
            if type(value) not in (float, int) or not 0 <= value <= maximum:
                raise ValueError("Invalid measurement in recording.")
        if row["elapsed_s"] <= previous:
            raise ValueError("Sample times must be increasing.")
        previous = row["elapsed_s"]
    return data


def compare(before, after):
    if before["demo"] != after["demo"]:
        raise ValueError("A simulated recording cannot serve as a baseline for a live recording.")
    first, last = before["samples"], after["samples"]
    lines = ["Performance comparison", "DEMO · Simulated data" if before["demo"] else "Local recordings",
             f"Before: {len(first)} samples over {first[-1]['elapsed_s']:g} s",
             f"After:  {len(last)} samples over {last[-1]['elapsed_s']:g} s",
             "Use the same machine, power mode and workload. Differences do not establish a cause.",
             "Changes in percentages are percentage points. P95 shows the upper end of the samples."]
    if any(r.get("error") or r.get("stopped") for r in (before, after)):
        lines.append("At least one recording ended early.")
    skipped = []
    for key, label in METRICS.items():
        pair = [stats(rows, key) for rows in (first, last)]
        if any(not entry or entry["count"] < max(3, math.ceil(0.6 * len(rows)))
               for rows, entry in zip((first, last), pair)):
            skipped.append(label)
            continue
        a, b = pair
        lines.extend(["", f"{label}    ({a['count']} vs {b['count']} readings)"])
        for field in ("median", "p95"):
            change = b[field] - a[field]
            lines.append(f"  {field.upper():6}  {a[field]:,.2f} to {b[field]:,.2f}    change {change:+,.2f}")
    if skipped:
        lines.extend(["", "Insufficient readings for comparison", "  " + ", ".join(skipped)])
    return "\n".join(lines) + "\n"
