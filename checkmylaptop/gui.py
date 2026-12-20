"""Desktop interface. Collection runs off the UI thread."""

import json
import tkinter as tk
from pathlib import Path
from queue import Empty, Queue
from threading import Thread, Event
from tkinter import filedialog, messagebox, ttk

from .collect import CONSENT_NOTICE, VERIFICATION_NOTICE, scan
from .compare import compare, read_recording
from .demo import snapshot
from .html_report import render_html
from .recording import DURATIONS, NOTICE, record, render_csv, render_recording
from .timeline import Timeline
from .guide_ui import Guide
from .report import build_report, render_text


class Application:
    def __init__(self, root: tk.Tk, demo: bool, verify_windows: bool = False):
        self.root = root
        self.demo = demo
        self.report = None
        self.messages = Queue()
        root.title("CheckMyLaptop" + (" · Demo" if demo else ""))
        root.geometry(f"{min(1090, root.winfo_screenwidth()-60)}x{min(765, root.winfo_screenheight()-90)}")
        root.minsize(740, 580)
        root.configure(bg="#f3f5f6")

        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure(".", background="#f3f5f6", foreground="#202f3c", font=("Segoe UI", 10))
        style.configure("TFrame", background="white")
        style.configure("TLabel", background="white")
        style.configure("TButton", background="white", bordercolor="#cad3d8", lightcolor="white",
                        darkcolor="white", focuscolor="#698597", width=0)
        style.configure("Treeview.Heading", background="#edf1f4", padding=(3, 6), relief="flat",
                        font=("Segoe UI", 9, "bold"))
        style.configure("Treeview", background="white", fieldbackground="white", borderwidth=0)
        style.configure("TNotebook", background="#f3f5f6", borderwidth=0)
        style.map("TNotebook.Tab", background=[("selected", "white"), ("!selected", "#e3e9ed")])
        style.configure("Shell.TFrame", background="#f3f5f6")
        style.configure("Title.TLabel", background="#f3f5f6", foreground="#132239",
                        font=("Segoe UI", 21, "bold"))
        style.configure("Body.TLabel", background="#f3f5f6", foreground="#34475a",
                        font=("Segoe UI", 10))
        style.configure("Scan.TButton", padding=(14, 9), background="#176245",
                        foreground="white", font=("Segoe UI", 10, "bold"))
        style.map("Scan.TButton", background=[("active", "#124c37"), ("disabled", "#45596b")])
        style.map("Scan.TButton", foreground=[("disabled", "#ffffff")])

        shell = ttk.Frame(root, padding=22, style="Shell.TFrame")
        shell.pack(fill="both", expand=True)
        heading = ttk.Frame(shell, style="Shell.TFrame")
        heading.pack(fill="x", pady=(0, 14))
        ttk.Label(heading, text="CheckMyLaptop", style="Title.TLabel").pack(side="left")
        self.mode = tk.StringVar(value="Simulated data" if demo else "Local Windows diagnostics")
        ttk.Label(heading, textvariable=self.mode,
                  style="Body.TLabel").pack(side="right")

        actions = ttk.Frame(shell, style="Shell.TFrame")
        actions.pack(fill="x", pady=(0, 10))
        self.scan_button = ttk.Button(actions, text="Run demo scan" if demo else "Scan laptop",
                                      command=self.start, style="Scan.TButton")
        self.scan_button.pack(side="left")
        self.stop = Event()
        self.record_button = ttk.Button(actions, text="Record performance", command=self.start_recording,
                                        padding=(10, 8))
        self.record_button.pack(side="left", padx=(12, 5))
        self.duration = ttk.Combobox(actions, values=[f"{n} s" for n in DURATIONS],
                                     state="readonly", width=7)
        self.duration.current(1)
        self.duration.pack(side="left")
        self.stop_button = ttk.Button(actions, text="Stop", state="disabled", command=self.stop.set,
                                      padding=(10, 8))
        self.stop_button.pack(side="left", padx=8)
        self.sample_button = ttk.Button(actions, text="Try sample", command=self.sample,
                                        padding=(10, 8))
        self.sample_button.pack(side="right")
        outputs = ttk.Frame(shell, style="Shell.TFrame")
        outputs.pack(fill="x", pady=(0, 8))
        self.export_button = ttk.Button(outputs, text="Save report", command=self.export,
                                        state="disabled", padding=(10, 8))
        self.export_button.pack(side="right")
        self.compare_button = ttk.Button(outputs, text="Compare", state="disabled",
                                         command=self.compare_recording, padding=(10, 8))
        self.compare_button.pack(side="right", padx=(0, 8))
        self.verify = tk.BooleanVar(value=verify_windows)
        if not demo:
            self.verify_option = ttk.Checkbutton(
                outputs, text="Verify Windows components (admin · up to 15 min)",
                variable=self.verify,
            )
            self.verify_option.pack(side="left")

        self.status = tk.StringVar(value="Simulated data" if demo else "Ready to scan · runs locally")
        ttk.Label(shell, textvariable=self.status, style="Body.TLabel").pack(anchor="w", pady=(0, 8))
        self.progress = ttk.Progressbar(shell, mode="indeterminate")

        style.configure("TNotebook.Tab", padding=(14, 7))
        style.configure("Treeview", rowheight=25)
        self.tabs = ttk.Notebook(shell)
        self.tabs.pack(fill="both", expand=True)
        panel = self.panel = ttk.Frame(self.tabs)
        self.timeline = Timeline(self.tabs)
        self.guide = Guide(self.tabs)
        self.tabs.add(panel, text="Report")
        self.tabs.add(self.guide, text="Repair guide · Panduan", state="disabled")
        self.tabs.add(self.timeline, text="Performance timeline", state="disabled")
        scrollbar = ttk.Scrollbar(panel)
        scrollbar.pack(side="right", fill="y")
        self.text = tk.Text(panel, wrap="word", padx=14, pady=12, bd=0,
                            background="white", foreground="#132239",
                            font=("Segoe UI", 11), yscrollcommand=scrollbar.set)
        self.text.pack(side="left", fill="both", expand=True)
        scrollbar.configure(command=self.text.yview)
        self.text.tag_configure("section", foreground="#125d50", spacing1=6, spacing3=4,
                                font=("Segoe UI", 13, "bold"))
        self.text.tag_configure("data", font=("Consolas", 10))
        self.text.tag_configure("high", foreground="#a72321", font=("Segoe UI", 11, "bold"))
        self.text.tag_configure("attention", foreground="#864b00", font=("Segoe UI", 11, "bold"))
        self.text.tag_configure("info", foreground="#22507a", font=("Segoe UI", 11, "bold"))
        self.show("Repair guide · Panduan diagnosis\n"
                  "Open the guide after a scan or recording for step-by-step help in English or Indonesian.\n\n"
                  "Explore a sample recording\n"
                  "Select Try sample to inspect a simulated slowdown without reading your laptop. "
                  "Choose Save report to keep an interactive HTML copy.\n\n"
                  "Check the whole laptop\n"
                  "Choose Scan laptop to review hardware, battery wear, boot history and Windows reliability.\n\n"
                  "Investigate a slowdown\n"
                  "Choose a duration, select Record performance and repeat the slow task. "
                  "Select a point on the timeline to inspect the processes active at that moment.\n\n"
                  "Scanning and recording are separate. Save the current report before starting another run.")
        self.scan_button.focus_set()

    def show(self, content):
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        for line in content.splitlines():
            tag = next((level for level in ("high", "attention", "info")
                        if line.startswith(f"[{level.upper()}]")), "")
            if line and not tag and not line.startswith(" ") and ":" not in line and len(line) < 53:
                tag = "section"
            elif line.startswith("  ") and "     " in line:
                tag = "data"
            self.text.insert("end", line + "\n", tag)
        self.text.configure(state="disabled")

    def busy(self, value):
        state = "disabled" if value else "normal"
        self.sample_button.configure(state=state)
        self.scan_button.configure(state=state)
        self.record_button.configure(state=state)
        self.duration.configure(state="disabled" if value else "readonly")
        if not self.demo:
            self.verify_option.configure(state=state)
        if value:
            self.mode.set("Simulated data" if self.demo else "Local Windows diagnostics")
            self.compare_button.configure(state="disabled")
            self.export_button.configure(state="disabled")
            self.report = None
            self.tabs.tab(self.guide, state="disabled")
            self.guide.clear()
        else:
            self.stop_button.configure(state="disabled")

    def sample(self):
        # A synthetic recording never changes consent or the mode of subsequent scans.
        preview = record(30, demo=True)
        self.timeline.reset()
        self.tabs.tab(self.timeline, state="normal")
        self.tabs.select(self.timeline)
        for row in preview["samples"]:
            self.timeline.append(row)
        self.timeline.metric.set("Busiest logical CPU (%)")
        self.timeline.jump_to_peak()
        self.finish_recording(preview)

    def finish_recording(self, report):
        self.report = report
        self.mode.set("Simulated data" if report["demo"] else "Local Windows diagnostics")
        self.guide.load(report)
        self.tabs.tab(self.guide, state="normal")
        self.show(render_recording(report))
        self.compare_button.configure(state="normal")
        self.export_button.configure(state="normal")
        state = "Partial recording" if report["error"] or report["stopped"] else "Recording complete"
        prefix = "Simulated data · " if report["demo"] else ""
        self.status.set(prefix + state + " · Select a point or save an interactive HTML report.")

    def start_recording(self):
        if not self.demo and not messagebox.askyesno(
                "Allow performance recording?", NOTICE, parent=self.root, default=messagebox.NO):
            self.status.set("Recording canceled")
            return
        seconds = DURATIONS[self.duration.current()]
        self.busy(True)
        self.stop.clear()
        self.stop_button.configure(state="normal")
        self.timeline.reset()
        self.tabs.tab(self.timeline, state="normal")
        self.tabs.select(self.timeline)
        self.show("Recording performance. The summary will appear here when the recording finishes.")
        self.status.set("Starting performance counters…")
        Thread(target=self.run_recording, args=(seconds,), daemon=True).start()
        self.root.after(75, self.poll)

    def run_recording(self, seconds):
        try:
            report = record(seconds, allow=not self.demo, demo=self.demo, stop=self.stop,
                            update=lambda row: self.messages.put(("sample", row)))
            self.messages.put(("recording", report))
        except OSError as exc:
            self.messages.put(("error", str(exc)))
        except Exception:
            self.messages.put(("error", "Could not read the performance counters. Try a diagnostic scan."))

    def start(self):
        allowed = False
        verify_windows = self.verify.get()
        if not self.demo:
            notice = CONSENT_NOTICE
            if verify_windows:
                notice += "\n\n" + VERIFICATION_NOTICE
            allowed = messagebox.askyesno(
                "Allow diagnostic scan?", notice,
                parent=self.root, default=messagebox.NO,
            )
            if not allowed:
                self.status.set("Scan canceled")
                return
        self.busy(True)
        self.tabs.select(self.panel)
        self.tabs.tab(self.timeline, state="disabled")
        self.timeline.reset()
        self.show("Collecting diagnostic data…")
        self.status.set("Collecting diagnostic data…")
        self.progress.pack(fill="x", side="bottom", pady=(8, 0))
        self.progress.start(14)
        Thread(target=self.run_scan, args=(allowed, verify_windows), daemon=True).start()
        self.root.after(75, self.poll)

    def run_scan(self, allowed, verify_windows):
        try:
            data = snapshot() if self.demo else scan(
                progress=lambda label: self.messages.put(("progress", label)),
                allow=allowed,
                verify_windows=verify_windows,
            )
            self.messages.put(("report", build_report(data, demo=self.demo)))
        except Exception:
            self.messages.put(("error", "The scan could not complete. Try again or report the issue."))

    def poll(self):
        try:
            while True:
                kind, value = self.messages.get_nowait()
                if kind == "progress":
                    self.status.set(value)
                    continue
                if kind == "sample":
                    self.timeline.append(value)
                    self.status.set(f"{'Demo' if self.demo else 'Recording'}  {value['elapsed_s']:.1f} s"
                                    "    Select a metric to inspect its history.")
                    continue
                self.progress.stop()
                self.progress.pack_forget()
                self.busy(False)
                if kind == "recording":
                    self.finish_recording(value)
                elif kind == "report":
                    self.report = value
                    self.show(render_text(value))
                    self.guide.load(value)
                    self.tabs.tab(self.guide, state="normal")
                    self.tabs.select(self.guide)
                    self.status.set("Demo complete" if self.demo else "Scan complete · Select a finding in Repair guide or review Report for coverage.")
                    self.export_button.configure(state="normal")
                else:
                    self.tabs.select(self.panel)
                    self.tabs.tab(self.timeline, state="disabled")
                    self.status.set("No report available")
                    self.show(value)
                return
        except Empty:
            self.root.after(75, self.poll)

    def compare_recording(self):
        path = filedialog.askopenfilename(title="Select an earlier recording from the same computer",
                                          filetypes=[("JSON recording", "*.json")])
        if not path:
            return
        try:
            text = compare(read_recording(Path(path)), self.report)
        except (OSError, ValueError) as exc:
            messagebox.showerror("Could not compare recordings", str(exc))
            return
        self.show(text + "\n" + render_recording(self.report))
        self.tabs.select(self.panel)
        self.status.set("Compared with an earlier recording. Save report exports the current recording only.")

    def export(self):
        recording = self.report.get("kind") == "recording"
        types = [("Interactive report", "*.html"), ("Text report", "*.txt"), ("JSON report", "*.json")]
        if recording:
            types.append(("CSV samples", "*.csv"))
        destination = filedialog.asksaveasfilename(
            title="Save diagnostic report", defaultextension=".html",
            initialfile="checkmylaptop-recording" if recording else "checkmylaptop-report",
            filetypes=types,
        )
        if not destination:
            return
        path = Path(destination)
        suffix = path.suffix.lower()
        if suffix == ".html":
            hide = False
            if recording and not self.report["demo"]:
                choice = messagebox.askyesnocancel(
                    "Hide application names?",
                    "Replace app names with labels like App 01 in this HTML copy? "
                    "Other measurements and the recording time will remain visible.",
                    parent=self.root, default=messagebox.YES)
                if choice is None:
                    return
                hide = choice
            content = render_html(self.report, hide_apps=hide)
        elif suffix == ".json":
            content = json.dumps(self.report, ensure_ascii=False, indent=2) + "\n"
        elif suffix == ".csv" and recording:
            content = render_csv(self.report)
        elif suffix == ".txt":
            content = render_recording(self.report) if recording else render_text(self.report)
        else:
            messagebox.showerror("Unsupported file type", "Choose one of the listed file extensions.")
            return
        try:
            path.write_text(content, encoding="utf-8-sig" if suffix == ".csv" else "utf-8", newline="")
        except OSError as exc:
            messagebox.showerror("Could not save the report", str(exc))
        else:
            self.status.set(("Simulated data · " if self.report["demo"] else "") + "Report saved")


def run(*, demo=False, verify_windows=False):
    root = tk.Tk()
    Application(root, demo, verify_windows)
    root.mainloop()
