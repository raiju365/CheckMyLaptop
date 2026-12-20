"""Explicit, opt-in directory lookups. Never send diagnostic or symptom text."""

from urllib.request import HTTPRedirectHandler, Request, build_opener
import json
import math
import os
import re
import subprocess
import sys
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode, urlsplit

# Localized directories are Indonesia-specific. Users can change the detected brand.
DIRECTORIES = {
    "Acer": "https://www.acerid.com/acer-service-center",
    "Advan": "https://advandigital.com/service-center/",
    "ASUS": "https://www.asus.com/id/support/service-center/indonesia/",
    "Dell": "https://www.dell.com/support/home/id-id",
    "HP": "https://support.hp.com/id-en/help/service-center",
    "Huawei": "https://consumer.huawei.com/id/support/service-center/",
    "Lenovo": "https://support.lenovo.com/id/id/partnerlocator",
    "MSI": "https://id.msi.com/page/service-location-new",
    "Samsung": "https://www.samsung.com/id/support/service-center/",
    "Zyrex": "https://www.zyrex.com/service-center",
}
BRANDS = tuple(sorted([*DIRECTORIES, "Axioo", "Apple", "Microsoft", "Gigabyte", "Razer", "Toshiba", "Infinix"]))
PLACES_KEY = "CHECKMYLAPTOP_PLACES_KEY"


def detect_brand(model):
    for alias, brand in (("asustek", "ASUS"), ("hewlett-packard", "HP"),
                         ("micro-star", "MSI"), ("alienware", "Dell"), ("thinkpad", "Lenovo")):
        if alias in model.casefold():
            return brand
    return next((b for b in BRANDS if re.search(r'\b' + re.escape(b) + r'\b', model, re.I)), "")


def maps(query, place_id=None):
    params = {"api": 1, "query": query}
    if place_id:
        params["query_place_id"] = place_id
    return "https://www.google.com/maps/search/?" + urlencode(params)


def city_name(text):
    value = " ".join(unicodedata.normalize("NFKC", text).split())
    if not 2 <= len(value) <= 80 or not all(c.isalpha() or c in " .,'-" for c in value):
        raise ValueError("Invalid area")
    return value


def search_url(brand, city=""):
    if brand not in BRANDS:
        raise ValueError("Unknown brand")
    area = city_name(city) if city.strip() else "near me"
    return maps(f"{brand} authorized laptop service center {area}")


def windows_location(*, consent=False):
    if not consent:
        raise PermissionError("Location permission required")
    if sys.platform != "win32":
        raise OSError("Requires Windows location services")
    powershell = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    script = """
    $ErrorActionPreference = 'Stop'
    Add-Type -AssemblyName System.Device
    $watch = New-Object System.Device.Location.GeoCoordinateWatcher
    try {
        if (-not $watch.TryStart($false,[TimeSpan]::FromSeconds(10))) { exit 2 }
        $point = $watch.Position.Location
        if ($point.IsUnknown -or $watch.Permission -eq 'Denied') { exit 3 }
        @($point.Latitude,$point.Longitude) | ConvertTo-Json -Compress
    } finally { $watch.Stop(); $watch.Dispose() }
    """
    result = subprocess.run([str(powershell), "-NoProfile", "-NonInteractive", "-Command", script],
                            capture_output=True, timeout=16, check=True,
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    lat, lon = json.loads(result.stdout.decode("utf-8-sig"))
    return coarse(lat, lon)


def coarse(lat, lon):
    if not (math.isfinite(lat) and math.isfinite(lon) and abs(lat) <= 90 and abs(lon) <= 180):
        raise ValueError("Invalid location")
    return round(lat, 2), round(lon, 2)


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        # Never forward an API key or a location request to a redirect target.
        return None


def _request(host, endpoint, payload=None, headers=None):
    request = Request(f"https://{host}{endpoint}", data=payload, headers={"User-Agent": "CheckMyLaptop/0.5 (+https://github.com/raiju365/CheckMyLaptop)", **(headers or {})})
    with build_opener(_NoRedirect).open(request, timeout=10) as response:
        if response.status != 200:
            raise OSError("Lookup unavailable")
        body = response.read(3_000_001)
        if len(body) > 3_000_000:
            raise ValueError("Response too large")
        return body.decode("utf-8-sig")


def places(brand, point, *, consent=False):
    """Google Places Text Search. Candidates only. No logs, cache or report fields."""
    if not consent:
        raise PermissionError("Search permission required")
    if brand not in BRANDS or not os.environ.get(PLACES_KEY):
        raise ValueError("Missing brand or key")
    lat, lon = coarse(*point)
    payload = {"textQuery": f"{brand} authorized laptop service center", "pageSize": 5,
               "locationBias": {"circle": {"center": {"latitude": lat, "longitude": lon}, "radius": 30000.0}}}
    headers = {"Content-Type": "application/json", "X-Goog-Api-Key": os.environ[PLACES_KEY],
               "X-Goog-FieldMask": "places.id,places.displayName,places.formattedAddress,places.businessStatus"}
    body = _request("places.googleapis.com", "/v1/places:searchText", json.dumps(payload).encode(), headers)
    results = []
    for row in json.loads(body).get("places", [])[:5]:
        if row.get("businessStatus") != "OPERATIONAL":
            continue
        name = row.get("displayName", {}).get("text", "")
        address = row.get("formattedAddress")
        if name and address and brand.casefold() in name.casefold():
            label = f"{name} · {address}"
            results.append((label, maps(label, row.get("id"))))
    return results


class Directory(HTMLParser):
    """Read only the manufacturer-published address fields. Fail closed on layout changes."""

    def __init__(self, brand):
        super().__init__()
        self.brand = brand
        self.addresses = []
        self.table = False
        self.row = []
        self.field = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if self.brand == "Advan":
            if tag == "table":
                self.table = attrs.get("id") == "tablepress-2"
            if self.table and tag == "tr":
                self.row = []
            if self.table and tag == "td" and attrs.get("class") in {"column-1", "column-2"}:
                self.field = []
        if self.brand == "Acer" and tag == "div" and "pelayanan-address" in attrs.get("class", "").split():
            self.field = []

    def handle_data(self, data):
        if self.field is not None:
            self.field.append(data)

    def handle_endtag(self, tag):
        if self.field is not None and tag == ("div" if self.brand == "Acer" else "td"):
            field = " ".join(" ".join(self.field).split())
            self.field = None
            if self.brand == "Acer":
                self.addresses.append(field)
            else:
                self.row.append(field)
        if self.table and tag == "tr" and len(self.row) == 2:
            self.addresses.append(" · ".join(self.row))
        if tag == "table":
            self.table = False


def directory(brand, city, *, consent=False):
    if not consent:
        raise PermissionError("Lookup permission required")
    if brand not in {"Acer", "Advan"}:
        raise ValueError("Use the manufacturer locator")
    area = city_name(city)
    url = urlsplit(DIRECTORIES[brand])
    parser = Directory(brand)
    parser.feed(_request(url.hostname, url.path))
    pattern = r"(?<!\w)" + re.escape(area) + r"(?!\w)"
    return [(a, maps(f"{brand} service center {a}")) for a in dict.fromkeys(parser.addresses)
            if 12 < len(a) <= 320 and re.search(pattern, a, re.I)][:12]
