import base64
import hashlib
import json
import re
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from checkmylaptop.__main__ import main
from checkmylaptop.demo import snapshot
from checkmylaptop.html_report import render_html
from checkmylaptop.recording import record
from checkmylaptop.report import build_report


def capture(html):
    return json.loads(html.split('type="application/json">', 1)[1].split('</script>', 1)[0])


class OfflineReportTests(unittest.TestCase):
    def test_recording_is_self_contained_and_script_matches_policy(self):
        report = record(30, demo=True)
        page = render_html(report)
        self.assertIn("Simulated data", page)
        self.assertIn("default-src 'none'", page)
        self.assertNotRegex(page, r'<(?:link|iframe|img)|<script [^>]*src=')
        script = re.search(r"<script>(.*?)</script>", page, re.S).group(1)
        digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
        self.assertIn("script-src 'sha256-" + digest + "'", page)
        self.assertEqual(capture(page)["rows"], report["samples"])

    def test_hide_names_before_serialization_without_changing_original(self):
        report = record(4, demo=True)
        page = render_html(report, hide_apps=True)
        for name in ("demo-render", "demo-browser", "demo-player", "demo-editor"):
            self.assertNotIn(name, page)
        self.assertIn("App names hidden", page)
        rows = capture(page)["rows"]
        self.assertEqual(rows[0]["processes"][0]["name"], rows[3]["processes"][0]["name"])
        self.assertNotEqual(rows[0]["processes"][0]["name"], rows[0]["processes"][1]["name"])
        self.assertEqual(report["samples"][0]["processes"][0]["name"], "demo-render")

    def test_process_names_are_inert_data(self):
        report = record(3, demo=True)
        name = '</script><img src="x">&零'
        report["samples"][0]["processes"][0]["name"] = name
        page = render_html(report)
        self.assertNotIn(name, page)
        self.assertEqual(capture(page)["rows"][0]["processes"][0]["name"], name)

    def test_scan_escapes_device_and_evidence(self):
        report = build_report(snapshot(), demo=True)
        report["overview"]["Model"] = "A < B & C"
        report["findings"][0]["evidence"].append("<b>test</b>")
        page = render_html(report)
        self.assertIn("A &lt; B &amp; C", page)
        self.assertIn("&lt;b&gt;test&lt;/b&gt;", page)
        self.assertIn("Storage needs attention", page)
        self.assertIn("Scan coverage", page)
        self.assertNotIn("demo-render", page)

    def test_no_findings_and_incomplete_capture(self):
        report = build_report(snapshot(), demo=True)
        report.update(conclusions=[], findings=[])
        self.assertIn("No findings from the available checks", render_html(report))
        partial = record(3, demo=True)
        partial["error"] = "Counter failed"
        partial["samples"][0].pop("cpu_percent")
        page = render_html(partial)
        self.assertIn("Recording ended early", page)
        self.assertNotIn("cpu_percent", capture(page)["rows"][0])

    def test_cli_exports_only_html_with_aliases(self):
        with tempfile.TemporaryDirectory() as root, patch("sys.stdout", StringIO()):
            html = Path(root) / "report.html"
            data = html.with_suffix(".json")
            self.assertEqual(main(["--demo", "--html", str(html)]), 0)
            self.assertIn("Laptop health", html.read_text(encoding="utf-8"))
            self.assertEqual(main(["--demo", "--record", "3", "--html", str(html),
                                   "--hide-apps", "--json", str(data)]), 0)
            self.assertNotIn("demo-render", html.read_text(encoding="utf-8"))
            self.assertIn("demo-render", data.read_text(encoding="utf-8"))

    def test_invalid_combinations_rejected_before_collection(self):
        with patch("sys.stderr", StringIO()), patch("checkmylaptop.__main__.record") as collect:
            for args in (["--hide-apps"], ["--html", "a", "--hide-apps"],
                         ["--html", "a", "--compare", "a", "b"],
                         ["--record", "5", "--html", "a", "--csv", "./a"],
                         ["--html", "a", "--json", "a"]):
                with self.assertRaises(SystemExit) as exc:
                    main(["--demo", *args])
                self.assertEqual(exc.exception.code, 2)
            collect.assert_not_called()
