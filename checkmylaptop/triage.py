"""Local symptom interview. Answers guide next steps, never add scan findings."""

import re

from .guidance import Plan
from .playbook import SOURCES


QUESTIONS = {
    "symptom": (
        ("Apa yang paling mirip dengan keluhan Anda?", "Which symptom best describes the problem?"),
        ("shutdown", "Mati atau restart sendiri", "Shuts down or restarts"),
        ("screen", "Layar gelap atau berkedip", "Dark or flickering screen"),
        ("slow", "Lambat atau macet", "Slow or frozen"),
        ("drain", "Baterai cepat habis", "Short battery life"),
        ("wifi", "Internet putus", "Connection drops"),
        ("other", "Pesan error atau lainnya", "Error message or other"),
    ),
    "shutdown": (
        ("Saat laptop mati, apa yang Anda perhatikan?", "What did you notice when it shut down?"),
        ("unplugged", "Saat memakai baterai", "Running on battery"),
        ("plugged", "Saat pengisi daya terpasang", "Charger connected"),
        ("load", "Saat main game atau kerja berat", "Gaming or heavy work"),
        ("screen", "Layar mati, suara masih ada", "Black screen, sound continues"),
        ("reboot", "Layar biru atau restart sendiri", "Blue screen or automatic restart"),
        ("unsure", "Belum yakin", "I'm not sure"),
    ),
}


def is_shutdown(text):
    """Distinguish laptop shutdowns from a screen, radio or app switching off."""
    phrase = " ".join(re.findall(r"[a-z0-9]+", text[:500].casefold()))
    if re.search(r"\b(restart|restarts|reboot|reboots|bsod|bluescreen|layar biru|blue screen)\b", phrase):
        return True
    if re.search(r"\b(layar|monitor|screen|display|wifi|wi fi|keyboard|lampu|bluetooth|aplikasi|app)\b", phrase):
        return False
    return bool(re.search(
        r"\b(mati|matinya|padam|shutdown|shut(?:s|ting)? down|(?:turn|power|switch)s? off|dies|cuts out)\b",
        phrase))


# Each entry has a Microsoft background reference, a possibility, two steps,
# a check and an alternative. Nothing here implies that Windows observed it.
HISTORY = ("Jika laptop stabil, tekan Win + R, ketik perfmon /rel dan tekan Enter. Pilih tanggal kejadian lalu buka tanda silang merah bila ada.",
           "If the PC is stable, press Win + R, enter perfmon /rel and press Enter. Select the date and open any red failure markers.")
POWER_HELP = ("Jika sering mati, hentikan pengujian. Minta teknisi memeriksa adaptor, baterai dan jalur daya. Bawa catatan waktunya.",
              "If shutdowns recur, stop testing. Take your notes to a technician for a check of the charger, battery and power circuit.")
ADVICE = {
    "unplugged": ("batt",
        ("Daya baterai mungkin turun mendadak. Persentase yang tampil saja belum menjelaskan penyebabnya.",
         "Battery power may have dropped suddenly. The displayed percentage alone cannot explain why."),
        ("Jangan sengaja mencabut pengisi daya untuk menguji. Ingat apakah laptop mati saat baterai masih terlihat cukup penuh.",
         "Do not unplug the charger to provoke a shutdown. Think back to the charge level just before it happened."),
        ("Jika laptop stabil, buka Terminal, ketik powercfg /batteryreport lalu tekan Enter. Buka file yang ditunjukkan.",
         "If the PC is stable, open Terminal, type powercfg /batteryreport and press Enter. Open the file at the path shown."),
        ("Di Recent usage, cari penurunan daya di sekitar waktu kejadian. Catatan yang kosong belum memastikan baterai sehat.",
         "Look for a charge drop around that time in Recent usage. Missing records cannot rule out a battery issue."),
        POWER_HELP),
    "plugged": ("event",
        ("Pasokan daya mungkin terputus sesaat. Adaptor, konektor atau gangguan Windows masih perlu dibedakan.",
         "Power may have been interrupted. The adapter, connector and a Windows crash are all possibilities."),
        ("Jika aman dan perangkat sudah mati, periksa bagian luar kabel dan konektor. Jangan pakai kabel rusak atau konektor yang panas.",
         "If safe and powered off, inspect the cable and connector from outside. Stop using damaged cables or hot connectors."),
        HISTORY,
        ("Cocokkan waktu kejadian dengan catatan Windows dan perubahan lampu pengisian yang Anda ingat. Jangan menggoyang kabel untuk menguji.",
         "Compare the time with Windows records and any charging light changes you recall. Do not wiggle the cable to test it."),
        POWER_HELP),
    "load": ("power",
        ("Saat beban meningkat, laptop membutuhkan lebih banyak daya dan menghasilkan lebih banyak panas. Keduanya perlu diperiksa.",
         "Heavy work increases both power demand and heat. Either could be involved."),
        ("Hentikan pekerjaan berat. Matikan laptop jika aman, biarkan dingin dan pastikan lubang udara tidak tertutup. Jangan ulangi beban untuk memancing gangguan.",
         "Stop heavy work. If safe, shut down, let it cool and check for blocked vents. Do not stress the laptop to trigger another shutdown."),
        HISTORY,
        ("Catat nama aplikasi, waktu kejadian dan apakah kipas atau suhu terasa tidak biasa. Catatan ini belum memastikan panas berlebih.",
         "Note the app, time and unusual fan noise or heat. These clues alone cannot confirm overheating."),
        ("Jika gangguan berulang, hentikan pemakaian berat dan minta pemeriksaan pendinginan, adaptor dan jalur daya.",
         "If it repeats, stop heavy use and have cooling, the adapter and power delivery checked.")),
    "screen": ("gpu",
        ("Jika suara masih berjalan, mungkin hanya tampilan yang terganggu. Laptop bisa tetap menyala.",
         "If audio continues, the display may have gone dark while the computer stayed on."),
        ("Saat layar gelap, coba naikkan kecerahan dan periksa apakah suara masih terdengar.",
         "When the screen is dark, try raising the brightness and listen for ongoing audio."),
        ("Jika Windows masih berjalan, tekan Win + Ctrl + Shift + B sekali untuk memulai ulang driver grafis. Tunggu beberapa detik.",
         "If Windows is running, press Win + Ctrl + Shift + B once to reset the graphics driver. Wait a few seconds."),
        ("Periksa apakah gambar kembali tanpa laptop menampilkan logo awal. Jika seluruh laptop mati, pilih Ubah jawaban.",
         "See whether the image returns without a boot logo. If the entire computer lost power, choose Change answer."),
        ("Jika tersedia, coba layar eksternal saat perangkat stabil. Laporkan ke teknisi layar mana yang bermasalah.",
         "If available, try an external monitor when stable. Tell support which display was affected.")),
    "reboot": ("event",
        ("Windows dapat memulai ulang setelah kesalahan sistem. Kode di layar membantu membedakannya dari listrik yang terputus.",
         "Windows can restart after a system error. A stop code helps distinguish this from a loss of power."),
        ("Gunakan foto yang sudah ada atau catat kode jika muncul lagi. Jangan sengaja memicu gangguan.",
         "Use an existing photo or note the stop code if it recurs. Do not provoke another crash."),
        HISTORY,
        ("Cari kegagalan Windows pada jam yang sama. Catatan bahwa Windows mati tidak normal saja belum menjelaskan penyebabnya.",
         "Look for a Windows failure at the same time. An unexpected shutdown record alone cannot identify the cause."),
        ("Jika restart berulang, hentikan pengujian dan minta teknisi memeriksa kode serta laporan crash Windows.",
         "If restarts continue, stop testing and ask a technician to review the stop code and crash report.")),
    "unsure": ("event",
        ("Kita perlu membedakan layar yang padam, Windows yang restart dan perangkat yang kehilangan daya.",
         "A dark display, a Windows restart and a loss of power can look similar."),
        ("Ingat kejadian terakhir. Apakah suara ikut berhenti, lampu daya padam atau logo awal muncul lagi? Jangan memaksa laptop mati untuk menguji.",
         "Think back to the last incident. Did audio stop, the power light go out or the boot logo return? Do not force another shutdown."),
        HISTORY,
        ("Jika suara tetap terdengar, pilih Ubah jawaban lalu pilih gangguan layar. Jika logo muncul kembali, pilih restart.",
         "If audio continued, choose Change answer and select the screen option. If the boot logo returned, select restart."),
        POWER_HELP),
    "slow": ("trace",
        ("Satu aplikasi atau aktivitas latar bisa menyebabkan jeda singkat yang terlewat saat scan.",
         "One app or background task can cause a brief pause that a scan misses."),
        ("Simpan pekerjaan. Jika laptop stabil dan tidak mati sendiri, pilih 30 s lalu Record performance.",
         "Save your work. If the PC is stable and does not shut down, choose 30 s and Record performance."),
        ("Gunakan aplikasi seperti biasa. Ingat detik saat jeda terasa. Setelah selesai, buka lagi Repair guide.",
         "Use the app normally and note when it pauses. Reopen Repair guide after recording."),
        ("Bandingkan detik tersebut dengan lonjakan di Performance timeline. Satu lonjakan saja belum membuktikan kerusakan.",
         "Compare that moment with peaks in Performance timeline. A single spike cannot prove a fault."),
        ("Jika masih macet, catat aplikasi yang aktif dan jam kejadian untuk pemeriksaan lebih lanjut.",
         "If it still freezes, note the active app and time for further investigation.")),
    "drain": ("batt",
        ("Durasi pemakaian bergantung pada aplikasi, layar dan kondisi baterai.",
         "Runtime depends on apps, the display and battery condition."),
        ("Buka Settings, lalu System dan Power & battery. Lihat Battery usage untuk mengetahui aplikasi yang paling banyak memakai daya.",
         "Open Settings, then System and Power & battery. Check Battery usage for high-demand apps."),
        ("Simpan pekerjaan dan tutup satu aplikasi yang tidak diperlukan. Gunakan tingkat kecerahan yang sama.",
         "Save work and close one unnecessary app. Keep brightness the same."),
        ("Bandingkan penurunan daya selama waktu dan aktivitas yang serupa.", "Compare battery drain over a similar time and workload."),
        ("Jika daya tetap cepat habis, minta pemeriksaan baterai dan pengisi daya.", "If runtime stays short, request a battery and charger check.")),
    "wifi": ("net",
        ("Gangguan bisa terjadi pada laptop, router atau layanan internet.", "The laptop, router or internet service may be involved."),
        ("Coba buka situs yang sama dari ponsel dengan Wi-Fi yang sama dan data seluler dimatikan.",
         "Open the same site on a phone using the same Wi-Fi with mobile data off."),
        ("Jika hanya laptop yang gagal, putuskan lalu sambungkan kembali Wi-Fi setelah menyimpan pekerjaan.",
         "If only the laptop fails, save work, disconnect and reconnect Wi-Fi."),
        ("Coba buka kembali situs di kedua perangkat.", "Recheck the site on both devices."),
        ("Jika keduanya gagal, hubungi pengelola jaringan. Jika hanya laptop, minta pemeriksaan adaptor Wi-Fi.",
         "If both fail, contact the network provider. If only the laptop fails, request a Wi-Fi adapter check.")),
    "other": ("perfo",
        ("Pesan lengkap dan waktu kejadian membantu mempersempit penyebab.", "The complete message and time help narrow down the cause."),
        ("Catat nama aplikasi, kode kesalahan dan tindakan terakhir sebelum gangguan.", "Note the app, error code and last action before the problem."),
        HISTORY,
        ("Cocokkan waktu dan nama aplikasi. Buka View technical details jika tersedia.", "Match the time and app name. Open View technical details if available."),
        ("Cari kode persis di situs dukungan aplikasi. Hindari mengirim data pribadi atau memasang alat perbaikan dari sumber asing.",
         "Look up the exact code on the app's support site. Keep personal details private and avoid untrusted repair tools.")),
}


def advice(topic, lang):
    index = 0 if lang == "id" else 1
    name = next(row[index + 1] for question in QUESTIONS.values() for row in question[1:] if row[0] == topic)
    ref, *pairs = ADVICE[topic]
    reason, first, second, check, fallback = (pair[index] for pair in pairs)
    evidence = ("Berdasarkan jawaban Anda. Penyebabnya belum terkonfirmasi.",
                "Based on your answer. The cause is still unconfirmed.")[index]
    return Plan("symptom_" + topic, name, evidence, reason, (first, second), check, fallback, SOURCES[ref], False)
