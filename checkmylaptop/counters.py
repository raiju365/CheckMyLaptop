"""Read local Windows performance counters in one PDH query, without extra packages."""

import ctypes as ct
import math
import os
import re
import sys
from collections import defaultdict

from .performance import MIB

# English paths work on localized Windows installations. Instance names remain local.
PATHS = {
    "cpu": r"\Processor Information(*)\% Processor Time",
    "dpc": r"\Processor Information(_Total)\% DPC Time",
    "interrupt": r"\Processor Information(_Total)\% Interrupt Time",
    "queue": r"\System\Processor Queue Length",
    "free": r"\Memory\Available MBytes",
    "commit": r"\Memory\% Committed Bytes In Use",
    "pages": r"\Memory\Pages Input/sec",
    "pool": r"\Memory\Pool Nonpaged Bytes",
    "disk_read": r"\PhysicalDisk(*)\Disk Read Bytes/sec",
    "disk_write": r"\PhysicalDisk(*)\Disk Write Bytes/sec",
    "read_time": r"\PhysicalDisk(*)\Avg. Disk sec/Read",
    "write_time": r"\PhysicalDisk(*)\Avg. Disk sec/Write",
    "disk_queue": r"\PhysicalDisk(*)\Avg. Disk Queue Length",
    "rx": r"\Network Interface(*)\Bytes Received/sec",
    "tx": r"\Network Interface(*)\Bytes Sent/sec",
    "gpu": r"\GPU Engine(*)\Utilization Percentage",
    "pid": r"\Process(*)\ID Process",
    "process_cpu": r"\Process(*)\% Processor Time",
    "io_read": r"\Process(*)\IO Read Bytes/sec",
    "io_write": r"\Process(*)\IO Write Bytes/sec",
    "private": r"\Process(*)\Private Bytes",
    "handles": r"\Process(*)\Handle Count",
    "threads": r"\Process(*)\Thread Count",
}

DWORD = ct.c_uint32
HANDLE = ct.c_void_p
MORE_DATA = 0x800007D2
DOUBLE = 0x200
NOCAP100 = 0x8000


class Value(ct.Structure):
    _fields_ = [("status", DWORD), ("number", ct.c_double)]


class Item(ct.Structure):
    _fields_ = [("name", ct.c_wchar_p), ("value", Value)]


class Query:
    """Each context owns one query. A failed optional counter does not abort a capture."""

    def __init__(self):
        if sys.platform != "win32":
            raise OSError("Performance recording requires Windows.")
        self.dll = ct.WinDLL("pdh.dll", winmode=0x800)  # LOAD_LIBRARY_SEARCH_SYSTEM32

        def bind(name, *args):
            fn = getattr(self.dll, name)
            fn.argtypes = args
            fn.restype = DWORD
            return fn

        self.open = bind("PdhOpenQueryW", ct.c_wchar_p, ct.c_size_t, ct.POINTER(HANDLE))
        self.close = bind("PdhCloseQuery", HANDLE)
        self.add = bind("PdhAddEnglishCounterW", HANDLE, ct.c_wchar_p, ct.c_size_t, ct.POINTER(HANDLE))
        self.collect = bind("PdhCollectQueryData", HANDLE)
        self.array = bind("PdhGetFormattedCounterArrayW", HANDLE, DWORD,
                          ct.POINTER(DWORD), ct.POINTER(DWORD), ct.c_void_p)
        self.single = bind("PdhGetFormattedCounterValue", HANDLE, DWORD,
                           ct.POINTER(DWORD), ct.POINTER(Value))
        self.handle = HANDLE()
        self.counters = {}

    def __enter__(self):
        if self.open(None, 0, ct.byref(self.handle)):
            raise OSError("Could not open Windows performance counters.")
        try:
            for key, path in PATHS.items():
                counter = HANDLE()
                if not self.add(self.handle, path, 0, ct.byref(counter)):
                    self.counters[key] = counter
            self.refresh()
            self.previous = self.read("pid")
            return self
        except BaseException:
            self.close(self.handle)
            raise

    def __exit__(self, *args):
        self.close(self.handle)

    def refresh(self):
        if self.collect(self.handle):
            raise OSError("Windows could not sample the performance counters.")

    @staticmethod
    def valid(value):
        return value.status in (0, 1) and math.isfinite(value.number) and value.number >= 0

    def read(self, key):
        handle = self.counters.get(key)
        if not handle:
            return {}
        fmt = DOUBLE | NOCAP100
        if "(*)" not in PATHS[key]:
            value = Value()
            if not self.single(handle, fmt, None, ct.byref(value)) and self.valid(value):
                return {"_Total": value.number}
            return {}
        # Instance counts may change while sizing the buffer.
        for _ in range(3):
            size, count = DWORD(), DWORD()
            if self.array(handle, fmt, ct.byref(size), ct.byref(count), None) != MORE_DATA:
                return {}
            if not 0 < size.value <= 32 * 1024 * 1024:
                return {}
            buf = ct.create_string_buffer(size.value)
            status = self.array(handle, fmt, ct.byref(size), ct.byref(count), buf)
            if status == MORE_DATA:
                continue
            if status or count.value * ct.sizeof(Item) > len(buf):
                return {}
            entries = (Item * count.value).from_buffer(buf)
            return {item.name: item.value.number for item in entries
                    if item.name and self.valid(item.value)}
        return {}

    def sample(self):
        self.refresh()
        data = {key: self.read(key) for key in PATHS}
        result = normalize(data, self.previous)
        self.previous = data["pid"]
        return result


def process_groups(data, previous, logical_count):
    """Join rates only when the same instance and PID were present at both ends."""
    groups = defaultdict(lambda: defaultdict(float))
    for instance, pid in data.get("pid", {}).items():
        if pid <= 4 or pid == os.getpid() or previous.get(instance) != pid:
            continue
        name = re.sub(r"#\d+$", "", instance).casefold()
        if name in {"_total", "idle", ""}:
            continue
        group = groups[name]
        group["instances"] += 1
        for key, field, divisor in (
            ("process_cpu", "cpu_percent", logical_count),
            ("io_read", "read_mib_s", MIB), ("io_write", "write_mib_s", MIB),
            ("private", "private_mib", MIB), ("handles", "handles", 1), ("threads", "threads", 1),
        ):
            value = data.get(key, {}).get(instance)
            if value is not None and divisor:
                group[field] += value / divisor
    rows = []
    for name, group in groups.items():
        row = {"name": name}
        for key, value in group.items():
            if key == "cpu_percent":
                value = min(100, value)
            row[key] = int(value) if key in {"instances", "handles", "threads"} else round(value, 3)
        rows.append(row)
    # Keep memory bounded even on systems with thousands of processes.
    leaders = {}
    for key in ("cpu_percent", "read_mib_s", "write_mib_s", "private_mib", "handles", "threads"):
        active = (r for r in rows if r.get(key, 0) > 0)
        for row in sorted(active, key=lambda r: -r[key])[:5]:
            leaders[row["name"]] = row
    return list(leaders.values())


def normalize(data, previous):
    """Strip raw instance identifiers and convert Windows units to report units."""
    result = {}
    cpu = data.get("cpu", {})
    logical = {key: min(100, round(value, 2)) for key, value in cpu.items()
               if re.fullmatch(r"\d+,\d+", key)}
    if logical:
        result["logical_cpu_percent"] = logical
        result["busiest_cpu_percent"] = max(logical.values())
    for key, field in (
        ("cpu", "cpu_percent"), ("dpc", "dpc_percent"), ("interrupt", "interrupt_percent"),
        ("queue", "cpu_queue"), ("free", "available_mib"), ("pages", "pages_input_s"),
        ("commit", "commit_percent"), ("pool", "nonpaged_mib"),
    ):
        value = data.get(key, {}).get("_Total")
        if value is not None:
            if field.endswith("_percent"):
                value = min(value, 100)
            result[field] = round(value / MIB if key == "pool" else value, 2)
    for key in ("rx", "tx"):
        rates = data.get(key, {})
        if rates:
            result[key + "_mib_s"] = round(sum(rates.values()) / MIB, 3)

    # Sum processes sharing the same GPU engine, never independent engines.
    engines = defaultdict(float)
    for name, usage in data.get("gpu", {}).items():
        match = re.fullmatch(r"pid_\d+_(luid_.+?_phys_\d+_eng_\d+)_engtype_(.+)", name, re.I)
        if match:
            engines[match.groups()] += usage
    if engines:
        winner = max(engines, key=engines.get)
        result["gpu_percent"] = round(min(100, engines[winner]), 2)
        result["gpu_engine"] = winner[1]

    disks = []
    for instance in sorted(set().union(*(data.get(k, {}) for k in
                                        ("disk_read", "disk_write", "disk_queue")))):
        match = re.match(r"^(\d+)(?:\s|$)", instance)
        if not match:
            continue
        disk = {"number": int(match[1])}
        queue = data.get("disk_queue", {}).get(instance)
        if queue is not None:
            disk["queue"] = round(queue, 3)
        for direction in ("read", "write"):
            rate = data.get("disk_" + direction, {}).get(instance)
            seconds = data.get(direction + "_time", {}).get(instance)
            if rate is not None:
                disk[direction + "_mib_s"] = round(rate / MIB, 3)
            if rate and seconds is not None:
                disk[direction + "_ms"] = round(seconds * 1000, 3)
        disks.append(disk)
    result["disks"] = disks
    for direction in ("read", "write"):
        field = direction + "_mib_s"
        rates = [disk[field] for disk in disks if field in disk]
        if rates:
            result["disk_" + field] = round(sum(rates), 3)
    result["processes"] = process_groups(data, previous, len(logical) or os.cpu_count())
    return result
