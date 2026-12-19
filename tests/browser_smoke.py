"""Exercise the two offline reports with simulated data in a real browser."""

import shutil
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from checkmylaptop.demo import snapshot
from checkmylaptop.html_report import render_html
from checkmylaptop.recording import record
from checkmylaptop.report import build_report


def check(browser, report, *, masked=False):
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda request: errors.append("Unexpected network request"))
    page.set_default_timeout(5000)
    page.set_content(render_html(report, hide_apps=masked))
    for width in (320, 1024):
        page.set_viewport_size({"width": width, "height": 900})
        assert page.evaluate("document.documentElement.scrollWidth") <= width
    if report.get("kind") == "recording":
        reading = page.locator("#reading")
        assert "99.19%" in reading.inner_text(), errors
        page.locator("#seek").press("Home")
        assert "1 s" in reading.inner_text()
        page.locator("#peak").click()
        assert "4 s" in reading.inner_text()
        page.locator("#sort").select_option("private_mib")
        leader = page.locator(".group").first.inner_text()
        assert ("App 02" if masked else "demo-browser") in leader
        if masked:
            assert "demo-browser" not in page.content()
        for i in range(page.locator("#metric option").count()):
            page.locator("#metric").select_option(index=i)
            page.locator("#peak").click()
            assert "No reading" not in reading.inner_text()
    else:
        page.locator("#filter").fill("battery")
        assert 0 < page.locator("#findings article:visible").count() < len(report["findings"])
        page.locator("#filter").fill("does-not-exist")
        assert page.locator("#empty").is_visible()
    assert page.pdf().startswith(b"%PDF")
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        chrome = shutil.which("google-chrome") or shutil.which("chromium")
        browser = pw.chromium.launch(executable_path=chrome)
        check(browser, build_report(snapshot(), demo=True))
        sample = record(30, demo=True)
        check(browser, sample)
        check(browser, sample, masked=True)
        browser.close()
    print("Offline reports passed browser, layout and PDF checks.")
