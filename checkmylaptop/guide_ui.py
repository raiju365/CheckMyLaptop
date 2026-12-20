"""Tk workflow for offline diagnosis followed by optional, user-initiated support."""

import os
from queue import Queue
from threading import Thread
import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser

from . import services
from .guidance import explain, plans
from .symptoms import route
from .triage import QUESTIONS, advice, is_shutdown
from .playbook import SOURCES


class Guide(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=12)
        self.lang = "id"
        self.report = None
        self.items = []
        top = ttk.Frame(self)
        top.pack(fill="x")
        self.choice = ttk.Combobox(top, state="readonly", width=30)
        self.choice.pack(side="left", fill="x", expand=True)
        self.choice.bind("<<ComboboxSelected>>", lambda event: self.show())
        self.language = ttk.Combobox(top, state="readonly", values=["Indonesia", "English"], width=11)
        self.language.current(0)
        self.language.pack(side="right", padx=(8, 0))
        self.language.bind("<<ComboboxSelected>>", self.translate)
        line = ttk.Frame(self)
        line.pack(fill="x", pady=8)
        self.label = ttk.Label(line)
        self.label.pack(side="left")
        self.input = ttk.Entry(line, width=18)
        self.input.pack(side="left", fill="x", expand=True, padx=6)
        self.input.bind("<Return>", lambda e: self.find())
        self.ask = ttk.Button(line, command=self.find)
        self.ask.pack(side="right")
        self.page = None
        self.answer = None
        self.options = ttk.Frame(self)
        self.reader = ttk.Frame(self)
        self.reader.pack(fill="both", expand=True)
        foot = ttk.Frame(self.reader)
        foot.pack(side="bottom", fill="x", pady=(8, 0))
        self.link = ttk.Button(foot, command=self.reference)
        self.again = ttk.Button(foot, command=self.more)
        self.done = ttk.Button(foot, command=self.resolved)
        self.service = ttk.Button(foot, command=self.lookup, state="disabled")
        for button in (self.link, self.done, self.again, self.service):
            button.pack(side="left", padx=(0, 6))
        self.back = ttk.Button(foot, command=lambda: self.question(self.page))
        self.notice = ttk.Label(self.reader, foreground="#664416", wraplength=650)
        self.notice.pack(fill="x", pady=(0, 5))
        scroll = ttk.Scrollbar(self.reader)
        scroll.pack(side="right", fill="y")
        self.text = tk.Text(self.reader, wrap="word", bg="#f6f8fa", fg="#152535", bd=0, padx=14, pady=8,
                            font=("Segoe UI", 11), width=40, height=6, yscrollcommand=scroll.set)
        self.text.pack(fill="both", expand=True)
        self.text.tag_configure("head", font=("Segoe UI", 12, "bold"), foreground="#13594b", spacing1=4)
        scroll.configure(command=self.text.yview)
        self.clear()

    def t(self, idn, en):
        return idn if self.lang == "id" else en

    def reset_interview(self):
        self.page = self.answer = None
        self.options.pack_forget()
        for w in self.options.winfo_children():
            w.destroy()
        self.back.pack_forget()
        self.reader.pack(fill="both", expand=True)
        self.link.configure(command=self.reference)
        self.again.configure(state="normal")
        self.service.configure(state="disabled")

    def clear(self):
        self.reset_interview()
        self.report = None
        self.items = []
        self.input.delete(0, "end")
        self.choice.set("")
        self.choice.configure(values=[])
        self.write("")
        self.service.configure(state="disabled")

    def load(self, report, index=0):
        self.clear()
        self.report = report
        self.items = plans(report, self.lang)
        labels = [f"{i}. {p.title}" for i, p in enumerate(self.items, 1)]
        if self.items[0].code == "unknown":
            labels[0] = self.t("Penyebab belum diketahui · Telusuri keluhan", "Cause unknown · Explore symptoms")
        self.choice.configure(values=labels)
        self.choice.current(index)
        self.label.configure(text=self.t("Apa keluhannya?", "What happened?"))
        self.ask.configure(text=self.t("Telusuri", "Explore"))
        self.link.configure(text=self.t("Rujukan", "Reference"))
        self.again.configure(text=self.t("Masih bermasalah", "Still happening"))
        self.service.configure(text=self.t("Cari servis", "Find service"))
        self.done.configure(text=self.t("Teratasi", "Resolved"))
        self.back.configure(text=self.t("Ubah jawaban", "Change answer"))
        if self.items[index].code == "unknown":
            self.question("symptom")
        else:
            self.show()

    def translate(self, event=None):
        self.lang = "id" if self.language.current() == 0 else "en"
        page, answer, symptom = self.page, self.answer, self.input.get()
        safety = self.again.instate(["disabled"])
        self.load(self.report, self.choice.current())
        self.input.insert(0, symptom)
        if page:
            self.question(page)
            if answer:
                self.choose(answer)
        elif safety:
            self.find()

    def write(self, content):
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        for i, line in enumerate(content.splitlines()):
            heading = not i or line in {"Cara mengecek", "Check the result", "Jika belum berhasil", "If it persists"}
            self.text.insert("end", line + "\n", "head" if heading else "")
        self.text.configure(state="disabled")
        self.text.yview_moveto(0)

    def show(self, fallback=False):
        self.reset_interview()
        item = self.items[self.choice.current()]
        if item.code == "unknown":
            self.question("symptom")
            return
        self.service.configure(state="normal" if fallback else "disabled")
        note = self.t("Simulasi. Data ini tidak berasal dari laptop Anda.", "Demo only. These are simulated readings.") if self.report["demo"] else ""
        if self.items[0].urgent:
            note += self.t(" Utamakan keselamatan dan cadangan data sebelum mengikuti jalur lain.",
                           " Protect yourself and back up important data before other tests.")
        elif not note:
            note = self.t("Pilih temuan di atas atau tulis keluhan singkat. Analisis berjalan lokal.",
                          "Choose a finding or describe a symptom. Analysis runs locally.")
        if not fallback:
            note += self.t(" Pilih Masih bermasalah untuk alternatif dan opsi servis.",
                           " Select Still happening for alternatives and service options.")
        self.notice.configure(text=note.strip())
        self.write(explain(item, self.lang, fallback))
        if fallback:
            self.text.see("end")

    def question(self, page):
        self.reset_interview()
        self.page = page
        self.reader.pack_forget()
        self.options.pack(fill="x")
        prompt, *options = QUESTIONS[page]
        box = self.options
        for col in range(2):
            box.columnconfigure(col, weight=1, uniform="answers")
        ttk.Label(box, text=self.t(*prompt), font=("Segoe UI", 12, "bold"),
                  foreground="#13594b").grid(row=0, column=0, columnspan=2, sticky="w", pady=(2, 6))
        for i, (key, idn, en) in enumerate(options):
            button = ttk.Button(box, text=self.t(idn, en), padding=(4, 6),
                                command=lambda k=key: self.choose(k))
            button.grid(row=1 + i // 2, column=i % 2, sticky="ew", padx=3, pady=2)
        if page == "shutdown":
            note = self.t("Pilih satu jawaban dari kejadian terakhir. Jangan sengaja membuat laptop mati lagi.",
                          "Choose one answer from the last incident. Do not try to trigger another shutdown.")
            ttk.Button(box, text=self.t("Keluhan lain", "Other symptom"),
                       command=lambda: self.question("symptom")).grid(row=4, column=0, sticky="w", pady=5)
        else:
            note = self.t("Klik salah satu pilihan di atas. Ini membantu menentukan langkah awal meski penyebabnya belum diketahui.",
                          "Choose an option above to get started, even if the cause is still unknown.")
        if self.report["demo"]:
            note = self.t("Simulasi. ", "Demo. ") + note
        ttk.Label(box, text=note, wraplength=600, foreground="#34475a").grid(
            row=5, column=0, columnspan=2, sticky="w", pady=(4, 0))

    def choose(self, key, fallback=False):
        if key in QUESTIONS:
            self.question(key)
            return
        page = self.page
        self.reset_interview()
        self.page, self.answer = page, key
        self.back.pack(side="left")
        item = advice(key, self.lang)
        self.service.configure(state="normal" if fallback else "disabled")
        note = self.t("Jika ada asap, bau terbakar atau baterai menggembung, hentikan penggunaan dan pengisian jika aman. Jangan lanjutkan tes.",
                      "If there is smoke, a burning smell or a swollen battery, stop use and charging if safe. Skip further tests.")
        if self.report["demo"]:
            note = self.t("Simulasi. ", "Demo. ") + note
        self.notice.configure(text=note)
        content = explain(item, self.lang, fallback)
        if page == "shutdown":
            for finding in self.items:
                if finding.code in {"restart", "graphics_crash", "hardware", "power"}:
                    prefix = self.t("Catatan Windows", "Windows record")
                    content = content.replace(item.evidence, item.evidence + "\n" + prefix + " · " + finding.evidence, 1)
                    break
        self.write(content)
        if fallback:
            self.text.see("end")

    def more(self):
        if self.answer:
            self.choose(self.answer, True)
        else:
            self.show(True)

    def reference(self):
        item = advice(self.answer, self.lang) if self.answer else self.items[self.choice.current()]
        webbrowser.open(item.source)

    def resolved(self):
        if self.again.instate(["disabled"]):
            self.notice.configure(text=self.t("Tunggu konfirmasi teknisi sebelum menggunakan perangkat.",
                                              "Wait for a technician to confirm it is safe before use."))
            return
        self.service.configure(state="disabled")
        self.notice.configure(text=self.t("Simpan laporan awal. Jika gejala kembali, ulangi pemeriksaan dan bandingkan.",
                                          "Save this report. Repeat the check if symptoms return."))

    def find(self):
        self.reset_interview()
        symptom = self.input.get()[:500].casefold().strip()
        if any(term in symptom for term in ("menggembung", "kembung", "terbakar", "asap", "bau gosong",
                                            "swollen", "swelling", "burning smell", "smoke", "bulging")):
            self.notice.configure(text=self.t("Periksa keselamatan terlebih dahulu.", "Check your safety first."))
            self.write(self.t(
                "Jika ada asap, bau terbakar, atau baterai menggembung\n"
                "1. Hentikan pemakaian dan pengisian jika aman. Jangan jalankan tes tambahan.\n"
                "2. Jangan buka atau tekan perangkat. Jika berasap atau terbakar, menjauh dan hubungi layanan darurat setempat.\n"
                "3. Setelah situasi aman, hubungi pusat servis resmi sebelum memakai atau membawa perangkat.",
                "If the battery is swollen or you notice smoke or a burning smell\n"
                "1. Stop use and charging if safe. Skip further tests.\n"
                "2. Do not open or press the device. If there is smoke or fire, move away and call local emergency services.\n"
                "3. Once safe, ask authorized service for advice before using or transporting the device."))
            self.service.configure(state="normal")
            self.link.configure(command=lambda: webbrowser.open(SOURCES["batt"]))
            self.again.configure(state="disabled")
            return
        if self.items[0].urgent:
            self.choice.current(0)
            self.show()
            demo = self.t("Simulasi. ", "Demo. ") if self.report["demo"] else ""
            self.notice.configure(text=demo + self.t(
                "Dahulukan peringatan di bawah ini sebelum menelusuri keluhan lain.",
                "Address this priority warning before investigating another symptom."))
            return
        if is_shutdown(symptom):
            self.question("shutdown")
            return
        index = route(self.items, symptom)
        if index is None or symptom in {"error", "eror", "masalah", "problem"}:
            self.question("symptom")
            return
        self.choice.current(index)
        self.show()

    def lookup(self):
        if not self.service.instate(["disabled"]):
            model = self.report.get("overview", {}).get("Model", "")
            Finder(self, services.detect_brand(model))


class Finder(tk.Toplevel):
    def __init__(self, parent, brand):
        super().__init__(parent)
        self.t = t = parent.t
        self.title(t("Cari servis", "Find service"))
        self.transient(parent.winfo_toplevel())
        self.grab_set()
        self.geometry("660x510")
        self.minsize(535, 420)
        body = ttk.Frame(self, padding=16)
        body.pack(fill="both", expand=True)
        ttk.Label(body, wraplength=495, text=t(
            "Cocokkan alamat di situs produsen dan telepon sebelum datang. Pastikan cabang melayani model Anda. Hasil Google Maps saja tidak membuktikan status resmi.",
            "Verify the address with the manufacturer and call before visiting. Check model coverage. A Google Maps listing alone does not prove authorization.")).pack(anchor="w")
        fields = ttk.Frame(body)
        fields.pack(fill="x", pady=12)
        ttk.Label(fields, text=t("Merek", "Brand")).pack(side="left")
        self.brand = ttk.Combobox(fields, values=services.BRANDS, state="readonly", width=13)
        self.brand.set(brand)
        self.brand.pack(side="left", padx=7)
        ttk.Label(fields, text=t("Kota (opsional)", "City (optional)")).pack(side="left")
        self.area = tk.StringVar()
        self.city = ttk.Entry(fields, width=14, textvariable=self.area)
        self.city.pack(side="left", padx=7, expand=True, fill="x")
        self.area.trace_add("write", lambda *_: self.reset())
        self.brand.bind("<<ComboboxSelected>>", self.reset)
        bar = ttk.Frame(body)
        bar.pack(fill="x")
        ttk.Button(bar, text=t("Situs produsen", "Manufacturer"), command=self.official).pack(side="left")
        ttk.Button(bar, text=t("Cari kota", "Search city"), command=self.local).pack(side="left", padx=6)
        ttk.Button(bar, text=t("Maps terdekat", "Maps near me"), command=self.near).pack(side="left")
        self.msg = ttk.Label(body, wraplength=500, foreground="#125d50")
        self.msg.pack(anchor="w", pady=10)
        self.msg.configure(text=t("Belum ada lokasi yang diakses. Anda bisa memakai kota tanpa GPS.",
                                  "No location accessed. Use a city instead of GPS if you prefer."))
        ttk.Button(body, text=t("Buka alamat di Google Maps", "Open address in Google Maps"),
                   command=self.open_selected).pack(side="bottom", pady=8)
        scroll = ttk.Scrollbar(body)
        scroll.pack(side="right", fill="y")
        self.results = tk.Listbox(body, bd=0, width=40, height=7, activestyle="none", exportselection=False,
                                  font=("Segoe UI", 10), yscrollcommand=scroll.set)
        horizontal = ttk.Scrollbar(body, orient="horizontal", command=self.results.xview)
        horizontal.pack(side="bottom", fill="x")
        self.results.configure(xscrollcommand=horizontal.set)
        self.results.pack(fill="both", expand=True)
        self.results.bind("<Double-1>", lambda e: self.open_selected())
        scroll.configure(command=self.results.yview)
        self.links = []
        self.generation = 0

    def reset(self, event=None):
        self.results.delete(0, "end")
        self.links.clear()
        self.generation += 1
        self.msg.configure(text="")

    def valid_brand(self):
        if self.brand.get() in services.BRANDS:
            return True
        self.msg.configure(text=self.t("Pilih merek perangkat dahulu.", "Select a device brand first."))
        return False

    def official(self):
        if self.valid_brand():
            url = services.DIRECTORIES.get(self.brand.get())
            if url:
                webbrowser.open(url)
            else:
                self.msg.configure(text=self.t("Direktori belum tersedia. Konfirmasi melalui dukungan merek.",
                                               "No directory here. Verify through the brand’s support channel."))

    def confirm(self, text):
        return messagebox.askyesno(self.title(), text, parent=self, default=messagebox.NO)

    def local(self):
        self.reset()
        if not self.valid_brand():
            return
        brand = self.brand.get()
        try:
            city = services.city_name(self.city.get())
        except ValueError:
            self.msg.configure(text=self.t("Masukkan nama kota saja.", "Enter a city name only."))
            return
        if brand in {"Acer", "Advan"}:
            if self.confirm(self.t("Unduh daftar dari situs produsen Indonesia? Kota disaring di perangkat Anda.",
                                   "Read the Indonesian manufacturer directory? City filtering stays on this PC.")):
                self.fetch(lambda: services.directory(brand, city, consent=True), True)
        else:
            self.open_maps(services.search_url(brand, city))

    def open_maps(self, url):
        if self.confirm(self.t("Buka Google Maps di peramban? Merek dan area pencarian akan dibagikan ke Google. Periksa status resmi di situs produsen.",
                               "Open Google Maps in your browser? Google receives the brand and search area. Check authorization with the manufacturer.")):
            webbrowser.open(url)

    def near(self):
        self.reset()
        if not self.valid_brand():
            return
        brand = self.brand.get()
        if not os.environ.get(services.PLACES_KEY):
            if self.confirm(self.t("Buka Google Maps untuk mencari servis merek ini di sekitar Anda? Maps menggunakan izin lokasi peramban. Aplikasi tidak membaca koordinat.",
                                   "Search for service near you in Google Maps? Maps uses browser location permissions. The app will not read coordinates.")):
                webbrowser.open(services.search_url(brand))
            return
        if self.confirm(self.t("Izinkan pembacaan lokasi Windows satu kali? Merek dan koordinat yang dibulatkan ke 0,01° dikirim ke Google Places. Biaya API dapat berlaku. Laporan tidak dikirim.",
                               "Use Windows location once? Brand and coordinates rounded to 0.01° go to Google Places. API charges may apply. No report is sent.")):
            self.fetch(lambda: services.places(brand, services.windows_location(consent=True), consent=True), False)

    def fetch(self, function, official):
        token = self.generation
        result = Queue()
        self.msg.configure(text=self.t("Mencari…", "Searching…"))

        def work():
            try:
                result.put(function())
            except Exception:
                result.put(None)  # Keep API errors and location out of UI logs.

        def poll():
            if token != self.generation:
                return
            if result.empty():
                self.after(120, poll)
                return
            rows = result.get()
            if not rows:
                self.msg.configure(text=self.t("Data tidak tersedia. Coba situs produsen atau cari berdasarkan kota di Maps.",
                                               "No results available. Try the manufacturer website or a city in Maps."))
                return
            self.msg.configure(text=self.t("Tercantum di direktori produsen Indonesia. Cakupan dapat terbatas.",
                                           "Listed in the Indonesian manufacturer directory. Coverage may be limited.")
                               if official else self.t("Google Maps · Kandidat, status resmi belum terkonfirmasi.",
                                                       "Google Maps · Candidates, authorization unconfirmed."))
            for name, url in rows:
                self.results.insert("end", name)
                self.links.append(url)
            self.results.select_set(0)

        Thread(target=work, daemon=True).start()
        self.after(120, poll)

    def open_selected(self):
        selected = self.results.curselection()
        if selected:
            self.open_maps(self.links[selected[0]])
        elif self.valid_brand():
            try:
                self.open_maps(services.search_url(self.brand.get(), services.city.get()))
            except ValueError:
                self.msg.configure(text=self.t("Periksa nama kota.", "Check the city name."))
