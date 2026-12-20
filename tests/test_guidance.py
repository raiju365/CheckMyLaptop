import json
import os
import subprocess
import unittest
from io import StringIO
from unittest.mock import patch
from urllib.parse import urlsplit, parse_qs

from checkmylaptop import services
from checkmylaptop.__main__ import main
from checkmylaptop.demo import snapshot
from checkmylaptop.guidance import BOOK, SOURCES, explain, plans
from checkmylaptop.html_report import render_html
from checkmylaptop.report import build_report
from checkmylaptop.symptoms import route


def codes(data):
    return [p.code for p in plans(build_report(data))]


class GuideTests(unittest.TestCase):
    def test_same_drive_combinations(self):
        data = snapshot()
        self.assertEqual(codes(data)[0], "storage_lock")
        events = data["sections"]["events"]["data"]["entries"]
        events[0]["current_boot"] = False
        self.assertEqual(codes(data)[0], "storage_pair")
        mapping = data["sections"]["volumes"]["data"]["disk_map"]["data"]
        mapping.append({"drive": "C:", "disk": 1})
        self.assertEqual(codes(data)[0], "storage")
        self.assertIn("volume", codes(data))
        events[0]["current_boot"] = True
        self.assertEqual(codes(data)[0], "storage_retry")
        events[1]["disk"] = 1
        self.assertEqual(codes(data)[0], "storage")

    def test_paging_and_commit_must_overlap(self):
        data = snapshot()
        self.assertIn("memory_all", codes(data))
        rows = data["sections"]["performance"]["data"]["samples"]
        for r in rows[:3]:
            r["commit_bytes"] = None
        for r in rows[-3:]:
            r["pages_input_sec"] = 0
        self.assertNotIn("memory_all", codes(data))
        self.assertIn("paging", codes(data))
        for r in rows:
            r["pages_input_sec"] = r["commit_bytes"] = None
        self.assertIn("ram_low", codes(data))
        self.assertNotIn("ram_fault", codes(data))

    def test_specific_hardware_evidence_and_escaping(self):
        data = snapshot()
        data["sections"]["inventory"]["data"]["devices"] = [
            {"Name": "<img src=x>", "ConfigManagerErrorCode": 28}]
        self.assertIn("missing_driver", codes(data))
        self.assertNotIn("<img src=x>", render_html(build_report(data)))
        self.assertIn("postboot", codes(data))
        for b in data["sections"]["windows_health"]["data"]["boots"]["data"]:
            b["BootPostBootTime"] = 10000
        self.assertIn("startup", codes(data))

    def test_complaints_cannot_create_faults_or_skip_data_risk(self):
        report = build_report(snapshot())
        urgent = plans(report)
        self.assertEqual(route(urgent, "SSD sering gagal baca"), 0)
        self.assertIsNone(route(urgent, "baterai cepat habis"))
        safe = [p for p in urgent if not p.urgent]
        for phrase in ("baterai cepat habis", "battery drains quickly"):
            self.assertEqual(safe[route(safe, phrase)].code, "battery")
        self.assertIsNone(route(safe, "wifi putus"))
        self.assertIsNone(route(safe, "???"))
        self.assertEqual(codes({"scanned_at": "", "sections": {}}), ["unknown"])

    def test_never_join_slow_intervals_across_disks(self):
        rows = [{"elapsed_s": i, "busiest_cpu_percent": 96, "cpu_percent": 40,
                 "disks": [{"number": i % 2, "queue": 2, "read_ms": 30}]} for i in range(20)]
        report = {"kind": "recording", "samples": rows}
        self.assertEqual([p.code for p in plans(report)], ["single"])
        for r in rows:
            r["disks"][0]["number"] = 0
        self.assertEqual([p.code for p in plans(report)], ["mixed"])
        for r in rows[:10]:
            r["busiest_cpu_percent"] = 24
        self.assertEqual([p.code for p in plans(report)], ["disk_load"])

    def test_brief_outlier_requires_coverage_and_separation(self):
        rows = [{"elapsed_s": i, "dpc_percent": 1} for i in range(20)]
        report = {"kind": "recording", "samples": rows}
        rows[7]["dpc_percent"] = 23
        spike = plans(report, "en")[0]
        self.assertEqual(spike.code, "spike")
        self.assertIn("second 7", spike.evidence)
        for row in rows[:5]:
            row["dpc_percent"] = None
        self.assertEqual(plans(report)[0].code, "unknown")
        for row in rows:
            row["dpc_percent"] = 20
        self.assertEqual([p.code for p in plans(report)], ["driver"])

    def test_both_languages_have_steps_check_and_fallback(self):
        for code, item in BOOK.items():
            self.assertIn(urlsplit(SOURCES[item["ref"]]).hostname,
                          {"support.microsoft.com", "learn.microsoft.com"})
            self.assertEqual(len(item["id"]), len(item["en"]))
            self.assertGreaterEqual(len(item["id"]), 6, code)
            self.assertTrue(all(item["id"]) and all(item["en"]))
        plan = plans(build_report(snapshot()))[0]
        self.assertNotIn(plan.fallback, explain(plan, fallback=False))
        self.assertIn(plan.fallback, explain(plan))

    def test_guided_cli_and_html_stay_local(self):
        with patch("checkmylaptop.services._request") as request, patch("subprocess.run") as system:
            for lang, args, text in [("id", [], "Jika belum berhasil"),
                                     ("en", ["--record", "30"], "If it persists")]:
                with patch("sys.stdout", new_callable=StringIO) as stream:
                    self.assertEqual(main(["--demo", "--guide", lang, *args]), 0)
                    self.assertIn(text, stream.getvalue())
            html = render_html(build_report(snapshot()))
            self.assertIn("Panduan diagnosis", html)
            self.assertIn("Repair guide", html)
            request.assert_not_called()
            system.assert_not_called()


class ServiceTests(unittest.TestCase):
    def test_consent_defaults_to_no(self):
        with patch("subprocess.run") as run, patch.object(services, "_request") as request:
            for fn, args in [(services.windows_location, ()), (services.places, ("ASUS", (0, 0))),
                             (services.directory, ("Acer", "Bandung"))]:
                with self.assertRaises(PermissionError):
                    fn(*args)
            run.assert_not_called()
            request.assert_not_called()

    def test_location_rounding_and_validation(self):
        result = subprocess.CompletedProcess([], 0, stdout=b"[-6.91384,107.60999]")
        with patch.object(services.sys, "platform", "win32"), patch("subprocess.run", return_value=result):
            self.assertEqual(services.windows_location(consent=True), (-6.91, 107.61))
        for lat in (float("nan"), 91):
            with self.assertRaises(ValueError):
                services.coarse(lat, 0)

    def test_places_minimal_payload_and_candidate_filter(self):
        row = {"id": "abc", "displayName": {"text": "ASUS test"}, "formattedAddress": "A & B",
               "businessStatus": "OPERATIONAL"}
        reply = {"places": [row, {**row, "businessStatus": "CLOSED_PERMANENTLY"},
                            {**row, "displayName": {"text": "Another company"}}]}
        with patch.dict(os.environ, {services.PLACES_KEY: "dummy-key"}), patch.object(
                services, "_request", return_value=json.dumps(reply)) as req:
            results = services.places("ASUS", (-6.91384, 107.60999), consent=True)
            host, path, body, headers = req.call_args.args
            self.assertEqual(host, "places.googleapis.com")
            self.assertEqual(headers["X-Goog-Api-Key"], "dummy-key")
            payload = json.loads(body)
            self.assertEqual(set(payload), {"textQuery", "pageSize", "locationBias"})
            self.assertEqual(payload["locationBias"]["circle"]["center"], {"latitude": -6.91, "longitude": 107.61})
            self.assertEqual(len(results), 1)
            self.assertNotIn("dummy-key", str(results))
            self.assertEqual(parse_qs(urlsplit(results[0][1]).query)["query_place_id"], ["abc"])

    def test_manufacturer_only_address_fields_and_local_city_filter(self):
        for brand, entry in (
            ("Acer", '<div class="pelayanan-address">Jalan Satu, Kota Bekasi</div>'),
            ("Advan", '<table id="tablepress-2"><tr><td class="column-1">Bekasi</td>'
                      '<td class="column-2">Jalan Satu</td></tr></table>'),
        ):
            with patch.object(services, "_request", return_value="<p>Bekasi, fake address</p>" + entry) as req:
                result = services.directory(brand, "Bekasi", consent=True)
                self.assertEqual(len(result), 1)
                self.assertNotIn("Bekasi", str(req.call_args))
                self.assertEqual(urlsplit(result[0][1]).hostname, "www.google.com")
                self.assertEqual(services.directory(brand, "Bogor", consent=True), [])

    def test_brand_and_search(self):
        self.assertEqual(services.detect_brand("ASUSTeK COMPUTER INC."), "ASUS")
        self.assertEqual(services.detect_brand("custom tower"), "")
        self.assertIn("near+me", services.search_url("Lenovo"))
        with self.assertRaises(ValueError):
            services.search_url("HP", "https://example.com/")
