"""Exercise the diagnostic collectors on an actual Windows runner."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from checkmylaptop.collect import scan
from checkmylaptop.report import build_report

snapshot = scan(allow=True)
sections = snapshot["sections"]
for name, entry in sections.items():
    print(f"{name}: {entry['state']}")
for required in ("inventory", "storage", "events", "performance", "network", "volumes",
                 "drivers", "platform", "windows_health", "protection"):
    if sections[required]["state"] != "checked":
        raise SystemExit(f"Windows collector failed: {required}")
if not sections["inventory"]["data"]["cpu"]:
    raise SystemExit("Windows inventory did not return a processor.")
if len(sections["performance"]["data"]["samples"]) != 8:
    raise SystemExit("Windows performance sample count is incorrect.")
report = build_report(snapshot)
assert report["schema_version"] == 2 and report["coverage"]
assert report["measurements"]["performance"]["processes"], "Process memory was not returned."
if "--require-native" in sys.argv:
    assert report["measurements"]["performance_source"] == "native", "Native performance collector was not used."
    native_samples = report["measurements"]["performance_samples"]
    assert all(row["memory_total_mib"] > 0 and row["commit_limit_bytes"] > 0 and
               0 <= row["cpu_percent"] <= 100 and row["disk_queue"] >= 0
               for row in native_samples), "Native performance counters were invalid."
details = report["measurements"]["diagnostic_details"]
assert details["volumes"]["volumes"], "No fixed volumes returned."
assert details["drivers"]["devices"], "No present device records returned."
assert details["platform"]["firmware"], "No firmware data returned."
assert details["windows_health"]["reboot"] is not None, "No servicing reboot data returned."

# Exercise PDH array layout and process joins on Windows, even without GPU drivers.
from checkmylaptop.recording import record, render_recording, render_csv

capture = record(4, allow=True)
assert len(capture["samples"]) >= 3, "Missing intervals"
assert all(0 <= row["cpu_percent"] <= 100 and row["available_mib"] > 0
           and row["logical_cpu_percent"] for row in capture["samples"]), "Invalid CPU or RAM data"
assert capture["process_peaks"]["private_mib"], "No matching process samples"
assert capture["disks"], "No individual disks reported"
assert "System measurements" in render_recording(capture)
assert "logical_cpu" in render_csv(capture)
print("Recorder coverage:", [key for key, stats in capture["metrics"].items() if stats])

# Exercise the actual Tk event loop with synthetic data. Never save live runner data.
import tempfile
import time
import tkinter as tk
from unittest.mock import patch
from tkinter import ttk
from checkmylaptop.gui import Application

root = tk.Tk()
root.withdraw()
try:
    app = Application(root, demo=True)
    app.duration.current(0)
    app.record_button.invoke()
    deadline = time.monotonic() + 20
    while app.report is None and time.monotonic() < deadline:
        root.update()
        time.sleep(0.02)
    assert app.report and len(app.timeline.rows) == 15
    app.timeline.slider.set(3)
    app.timeline.refresh()
    assert app.timeline.table.get_children()
    with tempfile.TemporaryDirectory() as directory:
        target = str(Path(directory) / "demo.json")
        with patch("checkmylaptop.gui.filedialog.asksaveasfilename", return_value=target):
            app.export()
        with patch("checkmylaptop.gui.filedialog.askopenfilename", return_value=target):
            app.compare_recording()
        assert "Performance comparison" in app.text.get("1.0", "end")
        app.sample_button.invoke()
        root.update()
        assert app.report["demo"] and app.timeline.slider.get() == 3
        guide = app.guide
        assert guide.items[0].code == "mixed" and guide.service.instate(["disabled"])
        guide.again.invoke()
        assert not guide.service.instate(["disabled"])
        guide.done.invoke()
        assert guide.service.instate(["disabled"])
        guide.language.current(1)
        guide.translate()
        assert "Check the result" in guide.text.get("1.0", "end")
        guide.input.insert(0, "baterai menggembung")
        guide.ask.invoke()
        assert "Stop use" in guide.text.get("1.0", "end") and guide.again.instate(["disabled"])
        guide.input.delete(0, "end")
        guide.show()
        assert guide.service.instate(["disabled"]) and not guide.again.instate(["disabled"])
        target_html = Path(directory) / "sample.html"
        with patch("checkmylaptop.gui.filedialog.asksaveasfilename", return_value=str(target_html)):
            app.export()
        assert "Simulated data" in target_html.read_text(encoding="utf-8")

    # Reproduce a scan with no matching evidence and use actual Tk buttons.
    guide.language.current(0)
    guide.translate()
    incomplete = build_report({"scanned_at": "", "sections": {}})
    with patch("checkmylaptop.services._request") as request, patch("webbrowser.open") as browser:
        guide.load(incomplete)
        assert guide.page == "symptom"
        guide.input.insert(0, "laptop sering mati")
        guide.ask.invoke()
        root.update()
        assert guide.page == "shutdown"
        answers = [w for w in guide.options.winfo_children() if isinstance(w, ttk.Button)]
        next(w for w in answers if w.cget("text") == "Belum yakin").invoke()
        assert guide.answer == "unsure" and guide.service.instate(["disabled"])
        assert "perfmon /rel" in guide.text.get("1.0", "end")
        guide.again.invoke()
        assert not guide.service.instate(["disabled"])
        guide.back.invoke()
        assert guide.page == "shutdown" and guide.service.instate(["disabled"])
        guide.input.delete(0, "end")
        guide.input.insert(0, "error")
        guide.ask.invoke()
        assert guide.page == "symptom" and not incomplete["findings"]
        request.assert_not_called()
        browser.assert_not_called()
finally:
    root.destroy()
print("Desktop recording, export and offline comparison passed.")
