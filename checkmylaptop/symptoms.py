"""Small bilingual multinomial Naive Bayes classifier for routing, never fault detection."""

from collections import Counter
from math import log
import re

# Each line is a short, manually labelled symptom vocabulary. No user text is retained.
INTENTS = {
    "storage storage_pair storage_lock storage_retry interruptions volume wear disk_load mixed":
        "ssd hdd disk drive penyimpanan storage file files berkas hilang rusak corrupt copy salin gagal baca tulis lambat unreadable disappears",
    "ram_fault memory_all paging commit ram_low":
        "memori memory ram penuh kehabisan penuh habis berat banyak tab browser freeze hang out memory allocation lag macet",
    "battery":
        "baterai batre batrai boros drop habis cepat dicas cas charging charge battery drains quickly runtime lasts pakai",
    "power":
        "panas suhu kipas melambat adaptor panas charger throttling thermal overheating fan heat hot power speed clock",
    "startup postboot update servicing":
        "boot booting startup menyala nyala masuk login awal restart update windows pembaruan desktop lama lambat loading starts slowly",
    "graphics graphics_crash gpu":
        "layar hitam berkedip kedip monitor grafis gambar gpu vga flicker screen display graphics video black blank game",
    "restart hardware":
        "mati mendadak restart sendiri tiba bluescreen bsod layar biru reboot crash shutdown power off blue crash",
    "device missing_driver driver":
        "driver perangkat port usb webcam kamera device error code kode audio suara speaker sound mouse keyboard detect terdeteksi",
    "network":
        "koneksi jaringan wifi wi fi internet putus network connected limited cannot connect disconnects",
    "single cpu mixed application spike":
        "aplikasi app aplikasi cpu processor render export ekspor patah tersendat lemot lambat stutter slow freezes hang",
}


def words(text):
    return re.findall(r"[a-z0-9]+", text.casefold())


TRAINING = {tuple(labels.split()): Counter(words(examples)) for labels, examples in INTENTS.items()}
VOCAB = set().union(*TRAINING.values())


def route(plans, complaint):
    """Abstain on ambiguity or unsupported predictions. Preserve urgent priorities."""
    tokens = set(words(complaint[:500])) & VOCAB
    if not tokens:
        return None
    ranked = []
    for labels, counts in TRAINING.items():
        score = sum(log((counts[t] + 1) / (sum(counts.values()) + len(VOCAB))) for t in tokens)
        ranked.append((score, labels))
    ranked.sort(reverse=True)
    if ranked[0][0] - ranked[1][0] < .3:
        return None
    return next((i for i, p in enumerate(plans)
                 if p.code in ranked[0][1] and (p.urgent or not plans[0].urgent)), None)
