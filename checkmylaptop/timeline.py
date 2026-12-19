"""Tk view for live readings and inspection of a completed recording."""

import tkinter as tk
from tkinter import ttk

from .recording import DISK_METRICS, METRICS, PROCESS_METRICS


class Timeline(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=14)
        self.rows = []
        self.traces = {}
        self.sort = "cpu_percent"
        top = ttk.Frame(self)
        top.pack(fill="x")
        self.metric = ttk.Combobox(top, state="readonly", width=36)
        self.metric.pack(side="left")
        self.metric.bind("<<ComboboxSelected>>", self.refresh)
        self.current = ttk.Label(top, font=("Segoe UI", 11, "bold"))
        ttk.Button(top, text="Jump to peak", command=self.jump_to_peak,
                   padding=(8, 5)).pack(side="right")
        self.current.pack(side="right", padx=8)
        self.graph = tk.Canvas(self, height=130, background="#ffffff", highlightthickness=0,
                               cursor="crosshair")
        self.graph.pack(fill="both", expand=True, pady=(12, 0))
        self.graph.bind("<Configure>", self.plot)
        self.graph.bind("<Button-1>", self.seek)
        self.graph.bind("<B1-Motion>", self.seek)
        self.slider = tk.Scale(self, orient="horizontal", showvalue=False, resolution=1,
                               highlightthickness=0, bd=0, background="#e3e9ed", troughcolor="#f3f5f6", command=self.refresh)
        self.slider.pack(fill="x", pady=(2, 8))
        self.caption = ttk.Label(self, text="Select a point in time. Click a column to rank process groups.")
        self.caption.pack(anchor="w", pady=(0, 7))
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True)
        headers = {"name": "Process group", **PROCESS_METRICS}
        self.table = ttk.Treeview(frame, columns=list(headers), show="headings", height=5)
        for key, label in headers.items():
            self.table.heading(key, text=label, command=lambda k=key: self.rank(k))
            self.table.column(key, anchor="w" if key == "name" else "e", stretch=key == "name",
                              width=max(88, len(label) * 8 + 20), minwidth=145 if key == "name" else 76)
        for axis in ("x", "y"):
            bar = ttk.Scrollbar(frame, orient="vertical" if axis == "y" else "horizontal",
                                command=getattr(self.table, axis + "view"))
            bar.pack(side="right" if axis == "y" else "bottom", fill=axis)
            self.table.configure(**{axis + "scrollcommand": bar.set})
        self.table.pack(fill="both", expand=True)
        self.reset()

    def reset(self):
        self.rows.clear()
        self.traces = {label: ("system", None, key) for key, label in METRICS.items()}
        self.metric.configure(values=list(self.traces))
        self.metric.current(0)
        self.table.delete(*self.table.get_children())
        self.current.configure(text="Waiting for samples")
        self.slider.configure(to=0)
        self.graph.delete("all")

    def append(self, row):
        self.rows.append(row)
        count = len(self.traces)
        for identifier in row.get("logical_cpu_percent", {}):
            self.traces["Logical CPU " + identifier + " (%)"] = ("cpu", identifier, None)
        for disk in row.get("disks", []):
            for key, label in DISK_METRICS.items():
                self.traces[f"Disk {disk['number']}  {label}"] = ("disk", disk["number"], key)
        if count != len(self.traces):
            self.metric.configure(values=list(self.traces))
        self.slider.configure(to=len(self.rows) - 1)
        self.slider.set(len(self.rows) - 1)
        self.refresh()

    def value(self, row):
        kind, identifier, key = self.traces[self.metric.get()]
        if kind == "cpu":
            return row.get("logical_cpu_percent", {}).get(identifier)
        if kind == "disk":
            return next((d.get(key) for d in row["disks"] if d["number"] == identifier), None)
        return row.get(key)

    def jump_to_peak(self):
        readings = [self.value(row) for row in self.rows]
        available = [i for i, value in enumerate(readings) if value is not None]
        if available:
            self.slider.set(max(available, key=readings.__getitem__))
            self.refresh()
        elif self.rows:
            self.current.configure(text="No readings")

    def seek(self, event):
        if not self.rows:
            return
        width = max(1, self.graph.winfo_width() - 82)
        t = (event.x - 62) * self.rows[-1]["elapsed_s"] / width
        self.slider.set(min(range(len(self.rows)), key=lambda i: abs(self.rows[i]["elapsed_s"] - t)))

    def plot(self, *_):
        canvas = self.graph
        canvas.delete("all")
        if not self.rows or canvas.winfo_height() < 50:
            return
        values = [self.value(row) for row in self.rows]
        ceiling = 100 if self.metric.get().endswith("(%)") else max(
            1, max((v for v in values if v is not None), default=1))
        width, height = canvas.winfo_width() - 82, canvas.winfo_height() - 36
        for fraction in (0, 0.25, 0.5, 0.75, 1):
            y = 12 + height * (1 - fraction)
            canvas.create_line(62, y, 62 + width, y, fill="#dde4ea")
            canvas.create_text(54, y, text=f"{fraction*ceiling:.4g}", anchor="e", fill="#495762")
        end = self.rows[-1]["elapsed_s"]
        for fraction in (0, 0.5, 1):
            canvas.create_text(62 + width*fraction, height+25, text=f"{fraction*end:.1f}s", fill="#495762")
        last = None
        for i, value in enumerate(values):
            x = 62 + width * self.rows[i]["elapsed_s"] / end
            selected = i == self.slider.get()
            if selected:
                canvas.create_line(x, 10, x, height + 12, fill="#a75129", dash=(3, 3))
            if value is None:
                last = None
                continue
            y = 12 + height * (1 - value / ceiling)
            if last:
                canvas.create_line(*last, x, y, width=2, fill="#125d50")
            if not last or selected:
                r = 4 if selected else 2
                canvas.create_oval(x-r, y-r, x+r, y+r, fill="#125d50", outline="")
            last = (x, y)

    def rank(self, key):
        self.sort = key
        self.refresh()

    def refresh(self, *_):
        if not self.rows:
            return
        row = self.rows[self.slider.get()]
        value = self.value(row)
        label = "Unavailable" if value is None else f"{value:g}"
        if value is not None and self.metric.get().endswith("(%)"):
            label = f"{value:g}%" + ("  " + row["gpu_engine"] if self.metric.get() == METRICS["gpu_percent"]
                                     and row.get("gpu_engine") else "")
        self.current.configure(text=f"{row['elapsed_s']:.1f} s     {label}")
        self.plot()
        self.table.delete(*self.table.get_children())
        groups = sorted(row.get("processes", []), key=lambda r: r["name"] if self.sort == "name"
                        else -r.get(self.sort, -1))
        self.caption.configure(text="Process groups at the selected time. Click a column to sort."
                               if groups else "No matched process readings in this interval.")
        for row in groups:
            cells = [f"{row['name']} ({row['instances']})"]
            cells.extend(f"{row[k]:,.2f}" if k in row and k not in ("threads", "handles")
                         else str(row.get(k, "N/A")) for k in PROCESS_METRICS)
            self.table.insert("", "end", values=cells)
