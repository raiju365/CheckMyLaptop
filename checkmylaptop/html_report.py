"""Self-contained reports. No remote assets, user-supplied markup or live queries."""

import base64
import hashlib
import json
from datetime import datetime
from html import escape
from pathlib import Path

from . import __version__
from .guidance import plans, explain
from .recording import DISK_METRICS, METRICS, PROCESS_METRICS

HERE = Path(__file__).parent


def esc(value):
    return escape(str(value))


def _finding(item, total=None):
    if total is not None:
        label = f"{item['samples']} of {total} samples"
    else:
        label = item.get("confidence") or item["severity"]
    evidence = "".join(f"<li>{esc(line)}</li>" for line in item.get("evidence", []))
    level = "urgent" if item.get("severity") == "high" else "issue"
    return (f'<article class="{level}"><small>{esc(label)}</small><h3>{esc(item["title"])}</h3>'
            + (f"<ul>{evidence}</ul>" if evidence else "")
            + f'<p><b>Next step</b> &nbsp;{esc(item["action"])}</p></article>')


def _health(report):
    coverage = report["coverage"]
    count = sum(row["state"] == "checked" for row in coverage.values())
    parts = [f'<p class="subtitle">{len(report["findings"])} findings · '
             f'{count} of {len(coverage)} checks complete</p>']
    if report["conclusions"]:
        parts.append("<h2>Diagnostic summary</h2>")
        parts.extend(_finding(item) for item in report["conclusions"])
    parts.append('<div class="line"><h2>Findings</h2><input type="search" id="filter" '
                 'aria-label="Filter findings" placeholder="Filter findings"></div><div id="findings">')
    parts.extend(_finding(item) for item in report["findings"])
    if not report["findings"]:
        parts.append("<p>No findings from the available checks. Review coverage before drawing conclusions.</p>")
    parts.append('</div><p hidden id="empty">No matching findings. Try another term.</p>')
    if report["overview"]:
        parts.append("<h2>Device</h2><dl>")
        parts.extend(f"<dt>{esc(k)}</dt><dd>{esc(v)}</dd>" for k, v in report["overview"].items())
        parts.append("</dl>")
    parts.append("<h2>Scan coverage</h2><dl>")
    for k, v in coverage.items():
        detail = " · " + esc(v["details"]) if v["details"] else ""
        parts.append(f'<dt>{esc(k)}</dt><dd><strong>{esc(v["state"].capitalize())}</strong>{detail}</dd>')
    parts.append("</dl><h2>Outside this scan</h2><ul>")
    parts.extend(f"<li>{esc(entry)}</li>" for entry in report["not_tested"])
    return "".join(parts) + "</ul>"


def _recording(report, hide_apps):
    rows = report["samples"]
    if hide_apps:
        # Never embed the original name, even in a hidden table or a JS variable.
        aliases = {}
        rows = [dict(row, processes=[
            dict(p, name=aliases.setdefault(p["name"], f"App {len(aliases)+1:02d}"))
            for p in row.get("processes", [])
        ]) for row in rows]
    data = dict(rows=rows, metrics=METRICS, disks=DISK_METRICS, processes=PROCESS_METRICS)
    payload = json.dumps(data, allow_nan=False, separators=(",", ":")).replace("<", r"\u003c")
    status = "App names hidden" if hide_apps else "Includes app names"
    parts = [f'<p class="subtitle">{len(rows)} samples · {rows[-1]["elapsed_s"]:g} seconds · {status}</p>']
    if report["error"] or report["stopped"]:
        parts.append('<p class="warning">Recording ended early. Only completed samples are shown.</p>')
    parts.append(f'<script id="capture" type="application/json">{payload}</script>')
    parts.append((HERE / "timeline.html").read_text(encoding="utf-8"))
    parts.append("<h2>What stood out</h2>")
    parts.extend(_finding(item, len(rows)) for item in report["findings"])
    if not report["findings"]:
        parts.append("<p>No sustained pattern met the screening thresholds. Check for gaps and short peaks.</p>")
    parts.append("<p>Missing readings are gaps. Disk latency covers active transfers only. "
                 "Process I/O can include file, device and network traffic. Activity at the same time "
                 "does not establish a cause.</p>")
    return "".join(parts)


def render_html(report, *, hide_apps=False):
    recording = report.get("kind") == "recording"
    if hide_apps and not recording:
        raise ValueError("App name masking only applies to performance recordings.")
    title = "Performance recording" if recording else "Laptop health"
    stamp = report["started_at" if recording else "scanned_at"]
    stamp = datetime.fromisoformat(stamp).isoformat(sep=" ", timespec="seconds").replace("+00:00", " UTC")
    mode = "Simulated data" if report["demo"] else "Local report"
    content = _recording(report, hide_apps) if recording else _health(report)
    # The guidance never embeds process names, symptom text or service searches.
    for lang, label in (("id", "Panduan diagnosis"), ("en", "Repair guide")):
        content += f'<details lang="{lang}"><summary><strong>{label}</strong></summary>'
        for plan in plans(report, lang):
            lines = explain(plan, lang).splitlines()
            body = "<br>".join(esc(line) for line in lines[1:])
            content += (f'<article><h3>{esc(plan.title)}</h3><p>{body}</p>'
                        f'<a rel="noreferrer" href="{esc(plan.source)}">Microsoft</a></article>')
        content += "</details>"
    style = (HERE / "report.css").read_text(encoding="utf-8")
    script = (HERE / "report.js").read_text(encoding="utf-8")
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; base-uri 'none'; form-action 'none'; style-src 'unsafe-inline'; script-src 'sha256-{digest}'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · CheckMyLaptop · {mode}</title>
<style>{style}</style>
</head><body><main>
<header><strong>CheckMyLaptop</strong><span>{mode}</span><button id="print">Print / PDF</button></header>
<small>{esc(stamp)}</small>
<h1>{title}</h1>
{content}
<footer>CheckMyLaptop {__version__} · Offline report. Review device and application details before sharing.</footer>
</main><script>{script}</script></body></html>"""
