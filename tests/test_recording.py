import csv
import json
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from threading import Event
from unittest.mock import patch

from checkmylaptop.__main__ import main
from checkmylaptop.compare import compare, read_recording
from checkmylaptop.counters import normalize, process_groups
from checkmylaptop.demo import snapshot
from checkmylaptop.performance import MIB
from checkmylaptop.recording import analyze, record, render_csv, render_recording, stats
from checkmylaptop.report import build_report, render_text


class CounterTests(unittest.TestCase):
    def test_process_instance_reuse_and_cpu_normalization(self):
        ids = {"app": 10000, "app#1": 10001, "other": 1234, "idle": 0, "System": 4}
        counters = {"pid": ids, "process_cpu": {"app": 200, "app#1": 50, "other": 1000},
                    "private": {"app": 3*MIB, "app#1": MIB}, "threads": {"app": 5, "app#1": 1}}
        with patch("checkmylaptop.counters.os.getpid", return_value=501):
            groups = process_groups(counters, dict(ids, other=1235), 4)
            self.assertEqual(groups, [{"name": "app", "instances": 2, "cpu_percent": 62.5,
                                       "private_mib": 4, "threads": 6}])
            self.assertEqual(process_groups(counters, {}, 4), [])

    def test_process_leaders_include_small_but_active_apps(self):
        ids = {f"p{i}": 70000 + i for i in range(100)}
        data = {"pid": ids, "private": {k: n*MIB for k, n in ids.items()},
                "io_read": {"p0": 8*MIB}}
        with patch("checkmylaptop.counters.os.getpid", return_value=400):
            groups = process_groups(data, ids, 8)
        self.assertEqual(len(groups), 6)
        self.assertIn("p0", {p["name"] for p in groups})

    def test_gpu_joins_only_matching_engines_and_hides_identifiers(self):
        row = normalize({"gpu": {
            "pid_55_luid_0x00000000_0x123_phys_0_eng_1_engtype_3D": 40,
            "pid_76_luid_0x00000000_0x123_phys_0_eng_1_engtype_3D": 45,
            "pid_76_luid_0x00000000_0x123_phys_0_eng_2_engtype_VideoDecode": 70,
            "pid_76_luid_0x00000000_0x456_phys_0_eng_1_engtype_3D": 30,
        }, "rx": {"private-adapter-name": 2*MIB}}, {})
        self.assertEqual(row["gpu_percent"], 85)
        self.assertEqual(row["gpu_engine"], "3D")
        self.assertEqual(row["rx_mib_s"], 2)
        self.assertNotIn("luid", str(row))
        self.assertNotIn("private-adapter-name", str(row))

    def test_cpu_subtotals_and_idle_disk_latency_are_excluded(self):
        row = normalize({"cpu": {"0,0": 88, "0,1": 22, "_Total": 55, "0,_Total": 100},
                         "disk_read": {"0 C:": MIB, "1 D:": 0, "_Total": MIB},
                         "read_time": {"0 C:": 0.04, "1 D:": 1}}, {})
        self.assertEqual(row["busiest_cpu_percent"], 88)
        self.assertEqual(row["disk_read_mib_s"], 1)
        self.assertEqual(row["disks"][0]["read_ms"], 40)
        self.assertNotIn("read_ms", row["disks"][1])
        self.assertNotIn("gpu_percent", row)

    def test_missing_rates_are_not_reported_as_zero(self):
        report = analyze([{"elapsed_s": 1, "available_mib": 0}])
        self.assertEqual(report["metrics"]["available_mib"]["peak"], 0)
        self.assertIsNone(report["metrics"]["cpu_percent"])
        self.assertEqual(report["findings"], [])

    def test_sustained_rules_require_same_sample_and_disk(self):
        rows = [{"elapsed_s": i + 1, "cpu_percent": 45, "busiest_cpu_percent": 96,
                 "disks": [{"number": 0, "queue": 0, "read_ms": 30},
                           {"number": 1, "queue": 2, "read_ms": 4}]} for i in range(5)]
        self.assertEqual(len(analyze(rows)["findings"]), 1)
        for r in rows[:2]:
            r["disks"][0]["queue"] = 1
        self.assertEqual(len(analyze(rows)["findings"]), 1)
        rows[2]["disks"][0]["queue"] = 1
        self.assertIn("Disk 0", analyze(rows)["findings"][1]["title"])

    def test_nearest_rank_percentile_and_median(self):
        result = stats([{"v": x} for x in range(1, 21)] + [{}], "v")
        self.assertEqual((result["p95"], result["median"], result["peak"]), (19, 10.5, 20))


class RecordingTests(unittest.TestCase):
    @patch("checkmylaptop.recording.Query")
    def test_consent_before_open_and_no_live_calls_in_demo(self, query):
        with self.assertRaises(PermissionError):
            record(30)
        record(3, demo=True)
        query.assert_not_called()

    @patch("checkmylaptop.recording.Query")
    def test_partial_capture_survives_counter_failure(self, query):
        query.return_value.__enter__.return_value.sample.side_effect = [
            {"cpu_percent": 12}, OSError("Lost counter")]
        with patch("checkmylaptop.recording.Event.wait", return_value=False):
            data = record(4, allow=True)
        self.assertEqual(len(data["samples"]), 1)
        self.assertIn("Partial recording", render_recording(data))
        query.return_value.__exit__.assert_called_once()

    def test_stop_returns_only_completed_samples(self):
        stop = Event()
        report = record(30, demo=True, stop=stop, update=lambda row: stop.set())
        self.assertTrue(report["stopped"])
        self.assertEqual(len(report["samples"]), 1)

    def test_csv_does_not_expose_formulas(self):
        report = record(3, demo=True)
        report["samples"][0]["processes"][0]["name"] = " =1+2"
        rows = list(csv.DictReader(StringIO(render_csv(report))))
        self.assertTrue(any(row["instance"] == "' =1+2" for row in rows))
        self.assertTrue(any(row["scope"] == "logical_cpu" and row["instance"] == "0,0" for row in rows))

    def test_offline_comparison_and_exports(self):
        with tempfile.TemporaryDirectory() as directory, patch("sys.stdout", StringIO()) as output:
            path = Path(directory) / "capture.json"
            csv_path = path.with_suffix(".csv")
            self.assertEqual(main(["--demo", "--record", "15", "--csv", str(csv_path),
                                   "--json", str(path)]), 0)
            self.assertIn("process", csv_path.read_text(encoding="utf-8-sig"))
            previous = read_recording(path)
            self.assertEqual(main(["--compare", str(path), str(path)]), 0)
            self.assertIn("change +0.00", output.getvalue())
            other = record(15, demo=True)
            for sample in other["samples"]:
                sample["cpu_percent"] = 100
            self.assertIn("to 100.00", compare(previous, other))
            other["demo"] = False
            with self.assertRaises(ValueError):
                compare(previous, other)
            for value in [None, "bad", -1, 101, float("nan"), True]:
                previous["samples"][0]["cpu_percent"] = value
                path.write_text(json.dumps(previous), encoding="utf-8")
                if value is None:
                    self.assertIsNone(read_recording(path)["samples"][0]["cpu_percent"])
                else:
                    with self.assertRaises(ValueError):
                        read_recording(path)

    def test_incompatible_cli_options(self):
        with patch("sys.stderr", StringIO()):
            for args in (["--record", "301"], ["--record", "2"], ["--csv", "a"],
                         ["--record", "10", "--verify-windows"], ["--record", "5", "--json", "a", "--csv", "a"]):
                with self.assertRaises(SystemExit) as exc:
                    main(["--demo", *args])
                self.assertEqual(exc.exception.code, 2)


class DeepScanTests(unittest.TestCase):
    def test_boot_trend_needs_repeated_evidence(self):
        data = snapshot()
        history = data["sections"]["windows_health"]["data"]["boots"]["data"]
        report = build_report(data)
        self.assertIn("boot_regression", {f["code"] for f in report["findings"]})
        self.assertIn("post-boot", render_text(report))
        history[1]["BootTime"] = history[2]["BootTime"] = 30000
        self.assertNotIn("boot_regression", {f["code"] for f in build_report(data)["findings"]})
        history.pop()
        self.assertNotIn("boot_regression", {f["code"] for f in build_report(data)["findings"]})

    def test_drive_wear_and_space_thresholds(self):
        data = snapshot()
        disk = data["sections"]["storage"]["data"][1]
        volume = {"drive": "D:", "size_bytes": 1000, "free_bytes": 99}
        data["sections"]["volumes"]["data"]["volumes"]["data"].append(volume)
        for wear, expected in ((0, False), (89, False), (90, True), (100, True), (255, False)):
            disk["wear"] = wear
            codes = [f["code"] for f in build_report(data)["findings"]]
            self.assertEqual("drive_wear" in codes, expected)
            self.assertEqual(codes.count("volume_space"), 1)

    def test_latency_requires_active_io(self):
        data = snapshot()
        for row in data["sections"]["performance"]["data"]["samples"]:
            row["disk_write_latency_ms"] = 90
            row["disk_read_latency_ms"] = 30
            row["disk_read_bytes_sec"] = 5200
        codes = {f["code"] for f in build_report(data)["findings"]}
        self.assertIn("disk_read_latency", codes)
        self.assertNotIn("disk_write_latency", codes)
