"""Offline expert system. Only measurements may activate a repair path."""

from dataclasses import dataclass
from math import ceil
from statistics import median

from .anomaly import isolated_peak
from .playbook import BOOK, SOURCES


@dataclass(frozen=True)
class Plan:
    code: str
    title: str
    evidence: str
    reason: str
    steps: tuple[str, ...]
    check: str
    fallback: str
    source: str
    urgent: bool


def plans(report, lang="id"):
    """Generate specific hypotheses before general ones. Never infer from missing values."""
    def tr(idn, en):
        return idn if lang == "id" else en

    out = []

    def add(code, evidence, urgent=False):
        book = BOOK[code]
        title, reason, *steps, check, fallback = book[lang]
        out.append(Plan(code, title, evidence, reason, tuple(steps), check, fallback,
                        SOURCES[book["ref"]], urgent))

    if report.get("kind") == "recording":
        _recording(report, add, tr)
    else:
        _health(report, add, tr)
    if not out:
        add("unknown", tr("Bukti yang tersedia belum cukup untuk menentukan penyebab.",
                          "There is too little evidence to isolate a cause."))
    return sorted(out, key=lambda p: not p.urgent)


def _health(report, add, tr):
    m = report["measurements"]
    details = m["diagnostic_details"]
    codes = {item["code"] for item in report["findings"]}
    storage = details["volumes"]
    dirty = {v["drive"] for v in storage.get("volumes") or [] if v.get("dirty") is True}
    mapped = set()
    for disk in m["storage"]:
        number = disk.get("number")
        errors = sum(disk.get(k) or 0 for k in ("read_uncorrected", "write_uncorrected"))
        if not errors and disk.get("health") not in {"Warning", "Unhealthy"}:
            continue
        volumes = sorted(d for d in dirty if number is not None and
                         {r["disk"] for r in storage.get("disk_map") or [] if r["drive"] == d} == {number})
        mapped.update(volumes)
        # The collector counts matching provider, disk number and current boot, before event truncation.
        retries = next((f.get("retries", 0) for f in report["findings"]
                        if f["code"] == "storage_health" and f.get("disk") == number), 0)
        label = f"Disk {number} · {disk.get('health') or '?'}"
        if errors:
            label += tr(f" · {errors} kesalahan baca/tulis", f" · {errors} uncorrected errors")
        if retries:
            label += tr(f" · {retries} percobaan ulang sejak boot", f" · {retries} retries this boot")
        if volumes:
            label += tr(" · sistem berkas perlu diperiksa di ", " · dirty volume ") + ", ".join(volumes)
        add("storage_lock" if volumes and retries >= 2 else "storage_pair" if volumes else
            "storage_retry" if retries >= 2 else "storage", label, True)
    if dirty - mapped or "file_system" in codes:
        add("volume", ", ".join(sorted(dirty - mapped)) or "NTFS 55", True)
    if "memory" in codes:
        add("ram_fault", "Windows Memory Diagnostic · 1202", True)
    if "hardware_crash_timing" in codes:
        add("hardware", tr("WHEA dan laporan crash berjarak maksimal 2 menit.",
                           "WHEA and a crash report occurred within two minutes."), True)
    elif "hardware" in codes:
        add("hardware", tr("Windows mencatat kesalahan perangkat keras (WHEA).",
                           "Windows logged a hardware error (WHEA)."))
    if "graphics_crash_timing" in codes:
        add("graphics_crash", tr("Display 4101 dan laporan crash berjarak maksimal 2 menit.",
                                 "Display 4101 and a crash report occurred within two minutes."))
    elif "display" in codes:
        add("graphics", "Display 4101")
    if codes & {"restart", "crash"} and not codes & {"hardware_crash_timing", "graphics_crash_timing"}:
        add("restart", "BugCheck 1001" if "crash" in codes else "Kernel-Power 41")

    perf = m["performance"]
    if codes & {"memory_paging", "memory_commit", "memory_low", "commit_limit"}:
        # High commit and paging must coincide in the SAME samples for the three-way path.
        same = sum(
            bool(row.get("memory_total_mib") and row.get("memory_available_mib") is not None
                 and row["memory_available_mib"] < min(1024, row["memory_total_mib"] * .1)
                 and (row.get("pages_input_sec") or 0) >= 50 and (row.get("disk_queue") or 0) >= 1
                 and row.get("commit_limit_bytes") and
                 (row.get("commit_bytes") or 0) >= .9 * row["commit_limit_bytes"])
            for row in m["performance_samples"])
        if same >= perf["required"]:
            add("memory_all", tr(f"Sisa RAM rendah, pembacaan data dari disk, antrean disk dan alokasi memori ≥90% terjadi bersamaan pada {same}/{perf['samples']} sampel.",
                                 f"Low RAM, page reads, queued I/O and ≥90% commit coincided in {same}/{perf['samples']} samples."))
        elif "memory_paging" in codes:
            n = perf["paging_count"]
            add("paging", tr(f"RAM rendah dan aktivitas disk bersamaan pada {n}/{perf['samples']} sampel.",
                             f"Low RAM and disk activity coincided in {n}/{perf['samples']} samples."))
        elif codes & {"commit_limit", "memory_commit"}:
            add("commit", tr("Alokasi memori Windows berulang kali mencapai 90% dari batasnya.",
                             "Memory commit repeatedly reached 90% of its limit."))
        else:
            add("ram_low", f"RAM · {perf['available_median_mib']:.0f} MiB " + tr("tersedia (median)", "available (median)"))
    elif "memory_exhaustion" in codes:
        add("commit", tr("Windows pernah kehabisan memori virtual (2004).", "Past virtual memory exhaustion (2004)."))
    if "boot_regression" in codes:
        boots = details["windows_health"]["boots"]

        def change(key):
            values = [b.get(key) for b in boots]
            if None in values:
                return None
            return (median(values[:3]) - median(values[3:])) / 1000
        total = change("BootTime")
        post = change("BootPostBootTime")
        if post is not None and post >= total * .6:
            add("postboot", tr(f"Startup +{total:.1f} dtk. Fase setelah desktop muncul +{post:.1f} dtk.",
                               f"Startup +{total:.1f} s. Post-boot +{post:.1f} s."))
        else:
            add("startup", tr(f"Median tiga startup terakhir naik {total:.1f} detik.",
                              f"Median startup time increased by {total:.1f} seconds."))
    if "component_store" in codes or "update_failure" in codes:
        status = m["component_store"].get("health")
        status = status if status in {"Repairable", "NonRepairable"} else ""
        labels = ["Windows Update 20"] if "update_failure" in codes else []
        if status:
            labels.append(status)
        add("servicing" if status else "update", " · ".join(labels))
    for finding in report["findings"]:
        if finding["code"] == "device_status":
            num = finding.get("device_code")
            add("missing_driver" if num == 28 else "device", f"{finding.get('device_name', 'Device')} · {num}")
    for i, battery in enumerate(m["battery"], 1):
        design = battery.get("DesignCapacity") or 0
        full = battery.get("FullChargeCapacity") or 0
        if design > 0 and 0 < full < .75 * design:
            add("battery", tr(f"Baterai {i}", f"Battery {i}") + f" · {full} / {design} mWh ({full/design:.0%})")
    if "firmware_limit" in codes:
        add("power", "Kernel-Processor-Power 37")
    if "network_addressing" in codes:
        add("network", tr("Alamat IPv4 hanya lokal dan konektivitas terbatas.",
                          "Only link-local IPv4 addressing and limited connectivity."))
    if codes & {"disk_activity", "disk_read_latency", "disk_write_latency", "storage_events", "drive_wear"}:
        if not codes & {"storage_health", "file_system", "volume_dirty"}:
            if "drive_wear" in codes:
                add("wear", tr("Keausan drive yang dilaporkan ≥90%.", "Reported drive wear ≥90%."))
            if "storage_events" in codes:
                add("interruptions", tr("Gangguan penyimpanan dalam 14 hari terakhir.",
                                        "Storage interruptions in the past 14 days."))
            if codes & {"disk_activity", "disk_read_latency", "disk_write_latency"}:
                add("disk_load", tr("Antrean disk muncul berulang kali.", "Repeated disk queues."))
    if "cpu_load" in codes:
        add("cpu", tr("Beban CPU berulang kali mencapai 90%.", "Repeated CPU load of at least 90%."))
    if "app_failures" in codes:
        add("application", tr("Windows mencatat aplikasi berhenti atau macet.", "App crash or hang recorded."))


def _recording(report, add, tr):
    rows = report["samples"]
    minimum = max(3, ceil(len(rows) * .6))

    def hits(key, value):
        return {i for i, row in enumerate(rows) if (row.get(key) or 0) >= value}

    def describe(label, indices):
        first = rows[min(indices)]["elapsed_s"]
        return f"{label} · {len(indices)}/{len(rows)} " + tr("sampel, mulai", "samples, first at") + f" {first:g} s"

    single = {i for i in hits("busiest_cpu_percent", 90)
              if rows[i].get("cpu_percent") is not None and rows[i]["cpu_percent"] < 70}
    disks = {}
    for i, row in enumerate(rows):
        for d in row.get("disks", []):
            if (d.get("queue") or 0) >= 1 and max(d.get("read_ms") or 0, d.get("write_ms") or 0) >= 25:
                disks.setdefault(d["number"], set()).add(i)
    paired = False
    for number, slow in sorted(disks.items()):
        if len(slow & single) >= minimum:
            add("mixed", describe(f"CPU (logical) ≥90% · Disk {number} ≥25 ms", single & slow))
            paired = True
        elif len(slow) >= minimum:
            add("disk_load", describe(f"Disk {number} ≥25 ms", slow))
    if not paired and len(single) >= minimum:
        add("single", describe(tr("Satu CPU logis ≥90%", "Logical CPU ≥90%"), single))
    for code, label, indices in (
        ("driver", "DPC / IRQ ≥10%", hits("dpc_percent", 10) | hits("interrupt_percent", 10)),
        ("gpu", "GPU ≥95%", hits("gpu_percent", 95)),
        ("cpu", "CPU ≥90%", hits("cpu_percent", 90)),
        ("commit", "Commit ≥90%", hits("commit_percent", 90)),
    ):
        if len(indices) >= minimum:
            add(code, describe(label, indices))

    peak = isolated_peak(rows)
    if peak:
        _, label, second, value, baseline = peak
        add("spike", f"{label} · {value:.1f}% " + tr("pada detik", "at second")
            + f" {second:g} · median {baseline:.1f}%")


def explain(plan, lang="id", fallback=True):
    check, again = ("Cara mengecek", "Jika belum berhasil") if lang == "id" else ("Check the result", "If it persists")
    parts = [plan.title, plan.evidence, plan.reason, ""]
    parts.extend(f"{n}. {step}" for n, step in enumerate(plan.steps, 1))
    parts += ["", check, plan.check]
    if fallback:
        parts += ["", again, plan.fallback]
    return "\n".join(parts)
