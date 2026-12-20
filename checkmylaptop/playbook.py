"""Reviewed, non-executable remediation paths with official background references."""

SOURCES = {'batt': 'https://support.microsoft.com/en-us/windows/caring-for-your-battery-in-windows-2db3e37f-5e7d-488e-9086-ed15320519e4',
 'boot': 'https://support.microsoft.com/en-us/windows/configure-startup-applications-in-windows-115a420a-0bff-4a6f-90e0-1934c844e473',
 'drive': 'https://learn.microsoft.com/en-us/troubleshoot/windows-server/backup-and-storage/troubleshoot-data-corruption-and-disk-errors',
 'driver': 'https://support.microsoft.com/en-us/windows/error-codes-in-device-manager-in-windows-524e9e89-4dee-8883-0afa-6bca0456324e',
 'event': 'https://learn.microsoft.com/en-us/troubleshoot/windows-client/performance/event-id-41-restart',
 'gpu': 'https://learn.microsoft.com/en-us/windows-hardware/drivers/display/timeout-detection-and-recovery',
 'net': 'https://support.microsoft.com/en-us/windows/fix-wi-fi-connection-issues-in-windows-9424a1f7-6a3b-65a6-4d78-7f07eee84d2c',
 'perfo': 'https://learn.microsoft.com/en-us/troubleshoot/windows-server/performance/troubleshoot-performance-problems-in-windows',
 'power': 'https://learn.microsoft.com/en-us/troubleshoot/windows-server/setup-upgrade-and-drivers/event-id-37-windows-kernel-processor-power',
 'ram': 'https://learn.microsoft.com/en-us/troubleshoot/windows-client/performance/introduction-to-the-page-file',
 'ramtest': 'https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/bug-check-0x1a--memory-management',
 'trace': 'https://learn.microsoft.com/en-us/windows-hardware/test/wpt/windows-performance-recorder',
 'update': 'https://support.microsoft.com/en-us/windows/using-system-file-checker-in-windows-365e0031-36b1-6031-f804-8fd86e0ef4ca',
 'wear': 'https://learn.microsoft.com/en-us/powershell/module/storage/get-storagereliabilitycounter',
 'whea': 'https://learn.microsoft.com/en-us/windows-hardware/drivers/whea/whea-hardware-error-events'}

BOOK = {}


def path(code, ref, *lines):
    """Pairs are title, interpretation, numbered actions, retest and fallback."""
    BOOK[code] = {"ref": ref, "id": tuple(x[0] for x in lines), "en": tuple(x[1] for x in lines)}


BACKUP = ("Jika drive masih stabil, salin dokumen terpenting ke drive lain. Buka beberapa salinan untuk memeriksanya.",
          "If the drive is stable, copy important files to another drive first. Open a few copies to verify them.")
STOP = ("Jika drive menghilang, berbunyi tidak normal atau gagal dibaca, hentikan pemakaian. Minta bantuan pemulihan data jika file penting belum aman.",
        "If the drive disappears, makes unusual noises or fails to read, stop using it. Seek data recovery help if files are at risk.")
DISK_TEST = ("Setelah data aman, buka alat diagnostik resmi merek drive. Pilih pemeriksaan singkat tanpa perbaikan. Catat kode hasilnya.",
             "Once your files are safe, run the drive maker’s short, read-only diagnostic. Write down its result code.")
DISK_RESULT = ("Periksa apakah alat produsen melaporkan kesalahan baru. Angka lama dapat tetap tersimpan.",
               "Check the manufacturer’s test for new errors. Old error counters can persist.")
DISK_NEXT = ("Jika tes gagal atau peringatan berulang, minta teknisi memeriksa drive, konektor dan pengontrol. Hindari format ulang.",
             "If the test fails or warnings recur, have the drive, connector and controller checked. Avoid reformatting.")
SAVE = ("Simpan pekerjaan dan tutup dokumen penting.", "Save your work and close important documents.")
RECORD = ("Pilih Record performance selama 30 detik. Ulangi tugas yang sama dan simpan hasilnya sebagai JSON.",
          "Select Record performance for 30 seconds. Repeat the task and save the result as JSON.")
COMPARE = ("Ulangi dengan mode daya yang sama. Pilih Compare dan buka rekaman awal. Bandingkan waktu selesai serta pola grafik.",
           "Repeat in the same power mode. Choose Compare, load the baseline and compare completion time and graph patterns.")
TRACE = ("Jika jeda berulang, catat waktu dan aplikasi yang aktif. Minta teknisi meninjau rekaman Windows Performance Recorder.",
         "If pauses recur, note the time and active app. Ask a technician to inspect a Windows Performance Recorder trace.")
HISTORY = ("Tekan Win + R, ketik perfmon /rel lalu tekan Enter. Pilih tanggal kejadian dan lihat detail tanda silang merah.",
           "Press Win + R, enter perfmon /rel and press Enter. Select the date and open the red failure markers.")
DEVICE = ("Tekan Win + X, pilih Device Manager. Klik dua kali perangkat terkait dan baca Device status pada tab General.",
          "Press Win + X and open Device Manager. Double-click the affected device and read Device status on the General tab.")
OEM = ("Cari model persis di situs produsen laptop. Cocokkan versi Windows dan gunakan hanya driver yang sesuai. Simpan pekerjaan sebelum memulai ulang.",
       "Look up the exact laptop model on its maker’s site. Use only a matching Windows driver. Save work before restarting.")
DTEST = ("Sesudah restart, periksa Device status dan coba kembali fungsi perangkat.",
         "After restarting, check Device status and test the device again.")
GFX = ("Di Device Manager, buka Display adapters. Buka Properties, lalu Driver. Catat versi dan tanggalnya.",
       "In Device Manager, open Display adapters, then Properties and Driver. Note the version and date.")
GTEST = ("Periksa apakah layar kembali normal dan apakah ada kejadian Display 4101 baru setelah dipakai seperti biasa.",
         "Check whether the display stays stable and whether new Display 4101 events appear during normal use.")
CHECK_RAM = ("Tekan Ctrl + Shift + Esc. Pilih Details, klik kanan judul kolom, lalu Select columns. Aktifkan Commit size dan urutkan dari terbesar.",
             "Press Ctrl + Shift + Esc. In Details, right-click a column heading, choose Select columns, enable Commit size and sort largest first.")
CLOSE = ("Simpan pekerjaan, tutup satu aplikasi yang Anda kenal melalui menu aplikasi, lalu ulangi tugas. Biarkan proses sistem berjalan.",
         "Save your work, close one familiar app through its own menu and repeat the task. Leave system processes running.")
MEM_TEST = ("Scan ulang saat beban kerja sama. Periksa apakah jeda berkurang dan peringatan memori menghilang.",
            "Scan again under the same workload. Check whether both the pauses and the memory warning subside.")
MEM_NEXT = ("Bila pemakaian satu aplikasi terus naik saat diam, perbarui aplikasi dan bandingkan sesudah dibuka ulang. Jika tetap terjadi, minta pemeriksaan kebocoran memori dan pengaturan memori virtual.",
            "If one app keeps growing while idle, update it and compare after reopening. If it persists, ask for a memory leak and virtual memory review.")

path("storage", "drive", ("Amankan data drive", "Protect the drive’s data"),
     ("Status drive atau kesalahan baca/tulis perlu dikonfirmasi. Kesalahan lama belum membuktikan kerusakan saat ini.",
      "Drive health or uncorrected errors need confirmation. Historical counters alone cannot confirm current failure."),
     STOP, BACKUP, DISK_TEST, DISK_RESULT, DISK_NEXT)
path("storage_retry", "drive", ("Windows perlu mengulang akses ke drive", "Repeated drive retries"),
     ("Peringatan drive disertai percobaan ulang pada disk yang sama sejak Windows menyala. Jalur koneksi juga mungkin bermasalah.",
      "The same disk shows a warning and repeated retries this boot. The connection could also be involved."),
     STOP, BACKUP, DISK_TEST, DISK_RESULT, DISK_NEXT)
path("storage_pair", "drive", ("Drive dan sistem berkas perlu diperiksa", "Drive and file system warnings"),
     ("Windows menandai volume yang berada di drive bermasalah. Mati mendadak juga dapat menyebabkan tanda ini.",
      "Windows flagged a volume on the affected drive. An interrupted shutdown can also set that flag."),
     STOP, BACKUP, DISK_TEST, DISK_RESULT,
     ("Jika drive lulus, minta pemeriksaan sistem berkas setelah cadangan diperiksa. Jika gagal, hentikan pengujian dan hubungi servis.",
      "If the drive passes, request a file system check after verifying backups. If it fails, stop testing and seek service."))
path("storage_lock", "drive", ("Lindungi data terlebih dahulu", "Protect your data first"),
     ("Peringatan drive, beberapa percobaan ulang dan masalah sistem berkas mengarah ke disk yang sama. Risiko kehilangan data meningkat. Penyebabnya bisa drive atau pengontrol.",
      "Drive warnings, repeated retries and a file system flag point to the same disk. Data is at risk. Either the drive or its controller could be involved."),
     STOP, BACKUP,
     ("Jangan lakukan tes beban, format, atau perbaikan otomatis. Catat nomor disk, volume dan jumlah kesalahan.",
      "Avoid stress tests, formatting and automatic repairs. Note the disk number, volume and error count."),
     ("Pastikan salinan dapat dibaca dari perangkat lain sebelum melanjutkan.", "Verify your copies on another device before proceeding."),
     ("Jika belum ada cadangan, prioritaskan pemulihan data. Jika sudah aman, minta servis menguji drive dan pengontrol sebelum memperbaiki sistem berkas.",
      "Without a backup, prioritize data recovery. Once safe, have service test the drive and controller before repairing the file system."))
path("volume", "drive", ("Periksa konsistensi sistem berkas", "Check file system consistency"),
     ("Windows menemukan tanda masalah pada sistem berkas. Ini bisa terjadi setelah listrik terputus.",
      "Windows flagged a file system problem. Power loss can leave this flag behind."),
     STOP, BACKUP,
     ("Jika drive sehat dan volume sudah diketahui, buka This PC, klik kanan drive, pilih Properties, Tools, Error checking. Baca hasil sebelum menyetujui perbaikan.",
      "If the drive is healthy and you know the affected volume, open This PC, right-click it and choose Properties, Tools, Error checking. Review the result before approving repairs."),
     ("Periksa apakah tanda kembali setelah sistem dimatikan secara normal.", "Check whether the flag returns after a normal shutdown."), DISK_NEXT)
path("interruptions", "drive", ("Koneksi penyimpanan sempat terganggu", "Storage access was interrupted"),
     ("Windows pernah kehilangan respons penyimpanan. Catatan ini bisa terkait kabel, pengontrol atau drive eksternal.",
      "A past interruption can involve a cable, controller or removable drive."),
     STOP, BACKUP, HISTORY, DISK_TEST, DISK_RESULT, DISK_NEXT)
path("wear", "wear", ("Konfirmasi usia pakai SSD", "Check SSD endurance"),
     ("Angka keausan mendekati batas yang dilaporkan. Artinya bergantung pada produsen.",
      "Reported wear is near its limit. Interpretation varies by manufacturer."),
     BACKUP, DISK_TEST, DISK_RESULT, DISK_NEXT)
path("ram_fault", "ramtest", ("Tes memori mencatat kesalahan", "Memory test reported errors"),
     ("Tes memori pernah gagal. Modul RAM, slot atau pengontrol mungkin terlibat. Hasil ini belum menentukan bagian yang rusak.",
      "A prior memory test failed. The memory module, slot or controller could be involved."),
     BACKUP, SAVE,
     ("Setelah data aman dan perangkat stabil, jalankan tes memori bawaan produsen. Ikuti petunjuk model dan catat kode kesalahan.",
      "Once backed up and stable, run the manufacturer’s memory diagnostic for your model. Record any error code."),
     ("Cek hasil tes baru, bukan hanya log lama.", "Check the new result separately from the historical log."),
     ("Jika gagal lagi, hentikan pekerjaan penting dan minta teknisi menguji modul serta slot secara terpisah.",
      "If it fails again, stop important work and have a technician test the modules and slots separately."))
path("memory_all", "ram", ("Memori mendekati batas dan disk ikut sibuk", "Memory pressure with queued reads"),
     ("RAM yang tersisa sedikit, Windows membaca data dari disk dan alokasi memori mendekati batasnya pada saat yang sama. Ini dapat membuat aplikasi membeku.",
      "Low available RAM, page reads and little commit headroom overlap. Applications may stall or fail allocations."),
     CHECK_RAM, CLOSE,
     ("Di Task Manager buka Performance, Memory. Bandingkan kedua angka Committed. Jangan menonaktifkan page file.",
      "Open Task Manager, Performance, Memory. Compare the two Committed values. Keep the page file enabled."),
     MEM_TEST, MEM_NEXT)
path("paging", "ram", ("Windows sering mengambil data dari disk", "Page reads overlap low RAM"),
     ("Saat RAM menipis, pembacaan halaman memori dan antrean disk meningkat. File yang dipetakan ke memori juga dapat ikut terbaca.",
      "Low RAM and disk queues coincide with page reads, which can include memory-mapped files."),
     CHECK_RAM, CLOSE, MEM_TEST, MEM_NEXT)
path("commit", "ram", ("Ruang memori virtual terbatas", "Virtual memory pressure"),
     ("Permintaan alokasi memori dapat mendekati batas Windows walau RAM belum penuh. Periksa pola saat gangguan terjadi.",
      "Allocations can approach the Windows commit limit even with spare RAM. Check during the incident."),
     CHECK_RAM, CLOSE, MEM_TEST, MEM_NEXT)
path("ram_low", "ram", ("RAM yang tersedia menipis", "Low available RAM"),
     ("Aplikasi mungkin berebut RAM. Data ini belum membuktikan RAM rusak atau disk menjadi penghambat.",
      "Applications may be competing for RAM. These readings alone do not indicate defective memory or a disk bottleneck."),
     RECORD, CLOSE, MEM_TEST, MEM_NEXT)
path("hardware", "whea", ("Periksa catatan perangkat keras", "Investigate hardware events"),
     ("WHEA mencatat masalah perangkat keras, termasuk kesalahan yang bisa dikoreksi. Catatan waktu belum menunjukkan komponen tertentu.",
      "WHEA includes corrected hardware errors. Timing alone cannot identify a faulty component."),
     BACKUP, HISTORY,
     ("Buka Event Viewer, Windows Logs, System. Cari WHEA-Logger pada jam tersebut dan catat ID serta bagian Error Source jika tersedia.",
      "Open Event Viewer, Windows Logs, System. Find WHEA-Logger at that time and note the ID and Error Source if shown."),
     ("Bedakan catatan lama dari kejadian baru. Hindari memancing crash dengan tes beban.", "Distinguish old records from fresh events. Avoid stress testing to provoke a crash."),
     ("Jika berulang, bawa waktu, ID dan kode layar biru ke teknisi untuk pemeriksaan daya dan perangkat.",
      "If repeated, take timestamps, event IDs and stop codes to a technician for hardware and power checks."))
path("graphics_crash", "gpu", ("Gangguan grafis berdekatan dengan crash", "Graphics recovery near a crash"),
     ("Windows memulihkan tampilan dekat waktu crash. Driver dan perangkat keras sama-sama mungkin terlibat.",
      "A display recovery occurred near a crash. Both software and hardware remain possible."),
     HISTORY, GFX, OEM, GTEST,
     ("Jika crash muncul lagi, hentikan beban grafis berat dan minta teknisi memeriksa dump crash serta daya GPU.",
      "If crashes recur, stop heavy graphics workloads and request crash dump and GPU power analysis."))
path("graphics", "gpu", ("Driver tampilan sempat tidak merespons", "Display driver timeout"),
     ("Windows memulihkan tampilan setelah respons terlambat. Periksa perubahan driver atau aplikasi saat layar berkedip.",
      "Windows recovered a stalled display. Look for app or driver changes around the flicker."),
     HISTORY, GFX, OEM, GTEST, TRACE)
path("restart", "event", ("Telusuri penyebab restart", "Trace an unexpected restart"),
     ("Catatan restart saja tidak membuktikan adaptor rusak. Cari kode layar biru atau gangguan sebelum komputer mati.",
      "A restart record alone cannot diagnose a bad power supply. Look for a stop code or earlier failure."),
     HISTORY, ("Buka Event Viewer, Windows Logs, System. Periksa catatan sebelum waktu restart, termasuk BugCheck 1001.",
               "Open Event Viewer, Windows Logs, System. Check events before the restart, including BugCheck 1001."),
     ("Catat apakah kejadian berulang saat memakai adaptor, baterai atau keduanya.", "Check if it recurs on AC, battery or both."),
     ("Jika sering mati, hentikan pengujian. Minta teknisi meninjau log dan jalur daya.", "If shutdowns recur, stop testing and request a power and crash log review."))
BOOT_CHECK = ("Bandingkan tiga startup baru dengan riwayat sebelumnya. Windows bisa melewatkan sebagian catatan.",
              "Compare three subsequent starts with the earlier history. Windows may omit some records.")
path("postboot", "boot", ("Desktop muncul tetapi belum siap dipakai", "Slowdown after the desktop appears"),
     ("Sebagian besar tambahan waktu terjadi setelah desktop muncul. Aplikasi startup atau layanan latar mungkin masih sibuk.",
      "Most of the increase occurs after the desktop appears. Startup apps or background services may still be busy."),
     ("Buka Task Manager, Startup apps. Catat status awal dan pilih satu aplikasi opsional yang dikenal dengan dampak tinggi.",
      "Open Task Manager, Startup apps. Note the initial state and choose one familiar high-impact optional app."),
     ("Pilih Disable untuk aplikasi tersebut saja, simpan pekerjaan dan restart. Biarkan antivirus, driver dan layanan sistem tetap aktif.",
      "Disable only that app, save work and restart. Leave security tools, drivers and system services alone."), BOOT_CHECK,
     ("Jika tidak membaik, pilih Enable untuk memulihkan pengaturan lalu periksa riwayat pembaruan.",
      "If timing does not improve, enable the app again and check update history."))
path("startup", "boot", ("Waktu startup meningkat", "Startup time increased"),
     ("Windows memerlukan waktu lebih lama. Pembaruan, driver atau akses disk dapat memengaruhi hasil.",
      "Windows starts more slowly. Updates, drivers or storage activity may contribute."),
     HISTORY, ("Cocokkan tanggal perubahan dengan Windows Update, Update history. Simpan pekerjaan dan selesaikan restart yang tertunda.",
               "Compare dates against Windows Update, Update history. Save work and complete any pending restart."), BOOT_CHECK, TRACE)
path("update", "update", ("Periksa pembaruan yang gagal", "Review update failures"),
     ("Kegagalan sebelumnya mungkin sudah teratasi pada percobaan berikutnya.", "A later installation may have resolved an earlier failure."),
     ("Buka Settings, Windows Update, Update history. Catat nomor KB dan cari pemasangan yang berhasil sesudahnya.",
      "Open Settings, Windows Update, Update history. Note the KB number and check for a later successful installation."),
     ("Jika masih gagal, simpan pekerjaan, restart jika diminta Windows lalu coba lagi satu kali.",
      "If unresolved, save work, restart if Windows requests it and retry once."),
     ("Pastikan nomor KB yang sama tercatat berhasil.", "Check for success for the same KB number."),
     ("Catat kode kegagalan. Gunakan Verify Windows components untuk memeriksa sistem jika Anda administrator.",
      "Record the failure code. If you administer this PC, use Verify Windows components to check the component store."))
path("servicing", "update", ("Komponen Windows perlu diperiksa", "Check Windows components"),
     ("Catatan kerusakan komponen bisa menjelaskan kegagalan pembaruan. Konfirmasi status terbaru sebelum mengubah sistem.",
      "A component store problem can interfere with updates. Confirm the latest state before changing anything."),
     SAVE, ("Jika ini perangkat kantor, hubungi TI. Di PC pribadi yang stabil dan sudah dicadangkan, buka salinan tepercaya sebagai administrator.",
            "Contact IT for managed devices. On a stable personal PC with backups, run a trusted copy as administrator."),
     ("Centang Verify Windows components lalu pilih Scan laptop. Tunggu hingga selesai. Aplikasi hanya memeriksa.",
      "Select Verify Windows components and Scan laptop. Wait for completion. The app only verifies."),
     ("Cari status Verified component store di Report. Healthy berarti pemeriksaan ini tidak mendeteksi kerusakan.",
      "Check Verified component store in Report. Healthy means this check found no corruption."),
     ("Jika Repairable, ikuti panduan Microsoft untuk DISM lalu SFC. Jika NonRepairable atau verifikasi gagal, hubungi teknisi sebelum instal ulang.",
      "For Repairable, follow Microsoft’s DISM and SFC guide. For NonRepairable or a failed check, seek help before reinstalling."))
path("missing_driver", "driver", ("Driver belum terpasang", "Driver missing"),
     ("Kode 28 berarti Windows belum memiliki driver untuk perangkat tersebut.", "Code 28 indicates that Windows lacks a driver for this device."),
     DEVICE, OEM, DTEST, ("Jika kode 28 masih ada, minta produsen mencocokkan varian perangkat. Hindari situs driver pihak ketiga.",
                        "If code 28 remains, ask the manufacturer to match the exact variant. Avoid third-party driver sites."))
path("device", "driver", ("Perangkat melaporkan masalah", "Device status error"),
     ("Kode di Device Manager menentukan langkah berikutnya. Kode 43, misalnya, berarti perangkat melaporkan masalah tanpa memastikan ada kerusakan fisik.",
      "Device Manager codes guide the next check. Code 43, for example, does not prove physical damage."),
     DEVICE, ("Cari kode persis di panduan Microsoft. Jika ada perubahan driver, catat tanggal dan versinya sebelum melakukan perubahan.",
              "Look up the exact code in the Microsoft guide. Note the current driver version and date before making changes."),
     OEM, DTEST, ("Bila kode tetap muncul, tunjukkan kode dan versi driver kepada produsen.", "If it persists, provide the code and driver version to the manufacturer."))
path("battery", "batt", ("Baterai menyimpan lebih sedikit energi", "Reduced battery capacity"),
     ("Kapasitas saat penuh berada di bawah 75% kapasitas rancangan. Batas pengisian dan pola penggunaan juga memengaruhi durasi.",
      "Full charge is below 75% of design capacity. Charge limits and workload also affect runtime."),
     ("Jika baterai menggembung atau berbau terbakar, hentikan penggunaan dan pengisian. Jangan buka casing. Hubungi servis.",
      "If swollen or smelling burnt, stop using and charging the device. Do not open it. Contact service."),
     ("Jika aman, cek batas pengisian di aplikasi produsen. Buka Terminal, ketik powercfg /batteryreport lalu buka file pada lokasi yang ditampilkan.",
      "If safe, check the maker’s charging limit. Open Terminal, run powercfg /batteryreport and open the file at the printed path."),
     ("Bandingkan Battery capacity history selama beberapa minggu dan waktu pakai pada beban yang serupa.",
      "Compare Battery capacity history over several weeks and runtime under similar use."),
     ("Jika waktu pakai tetap pendek, minta pemeriksaan baterai dan adaptor sesuai model.", "If runtime stays short, request a battery and adapter test for this model."))
path("power", "power", ("Firmware membatasi kecepatan CPU", "Firmware limited CPU speed"),
     ("Pembatasan dapat berkaitan dengan daya, panas atau kebijakan firmware. Suhu CPU belum dapat disimpulkan.",
      "Power, cooling or firmware policy may limit speed. This event cannot establish CPU temperature."),
     ("Jika perangkat sangat panas atau berbau terbakar, hentikan penggunaan. Jika aman, letakkan di permukaan keras dan pastikan ventilasi bebas.",
      "Stop if dangerously hot or smelling burnt. If safe, place it on a firm surface and leave vents clear."),
     ("Periksa spesifikasi adaptor yang disetujui produsen. Catat mode daya saat gejala terjadi. Jangan mematikan pembatas suhu.",
      "Check the manufacturer’s adapter specification. Note the power mode at the time. Leave thermal protection enabled."),
     ("Cari kejadian baru bernomor 37 saat pemakaian normal.", "Look for a new event 37 during ordinary use."),
     ("Jika berulang, minta pemeriksaan adaptor, kipas dan sistem pendingin.", "If it recurs, request adapter, fan and cooling checks."))
path("network", "net", ("Koneksi hanya mencapai jaringan lokal", "Limited network configuration"),
     ("Perangkat mungkin belum menerima alamat dari router. Ini bisa wajar pada jaringan khusus.",
      "The router may not have assigned an address. Some local-only networks deliberately use this setup."),
     ("Coba perangkat lain di jaringan yang sama. Jika keduanya gagal, periksa status router atau hubungi pengelola jaringan.",
      "Try another device on the same network. If both fail, check the router or contact the network owner."),
     ("Jika hanya laptop ini yang gagal, putuskan dan sambungkan kembali jaringan yang dikenal. Jangan ubah alamat IP kantor.",
      "If only this laptop fails, disconnect and reconnect to a known network. Keep managed IP settings unchanged."),
     ("Scan ulang dan periksa koneksi ke layanan yang biasa digunakan.", "Repeat the scan and test a familiar service."),
     ("Jika tetap terbatas, minta pengelola memeriksa pemberian alamat jaringan (DHCP) dan driver adaptor.", "Ask for a DHCP and network driver check if access stays limited."))
path("application", "perfo", ("Aplikasi sempat macet", "An app stopped responding"),
     ("Riwayat lama perlu dicocokkan dengan waktu keluhan.", "Match the recorded failure to the time of the symptom."),
     HISTORY, ("Catat nama aplikasi yang berulang kali muncul. Periksa pembaruan melalui sumber resminya.", "Identify the recurring app. Check its official update channel."),
     ("Ulangi tindakan yang sama dan lihat apakah kegagalan tercatat lagi.", "Repeat the same action and check for new failures."), TRACE)

for key, title, cause, action in [
    ("cpu", ("Beban CPU tinggi", "Sustained CPU demand"),
     ("Pekerjaan berat atau proses latar dapat memenuhi kapasitas CPU.", "The task or a background process may occupy the processor."), CLOSE),
    ("single", ("Satu prosesor logis sangat sibuk", "Localized CPU demand"),
     ("Satu bagian pekerjaan mungkin menunggu CPU meski penggunaan total masih rendah.", "One part of the task may be waiting for CPU time despite spare overall capacity."),
     ("Pilih Busiest logical CPU, tekan Jump to peak, lalu urutkan tabel berdasarkan CPU. Coba ulang dengan satu pekerjaan paralel lebih sedikit.",
      "Select Busiest logical CPU, choose Jump to peak and rank by CPU. Repeat with one fewer concurrent task.")),
    ("disk_load", ("Antrean disk meningkat", "Storage queue pressure"),
     ("Banyak permintaan bersamaan bisa menunda pembacaan. Latensi saja tidak membuktikan kerusakan.", "Concurrent requests can delay reads. Latency alone cannot prove failure."),
     ("Bandingkan latensi baca dan tulis pada disk yang sama. Jika aman, jeda sinkronisasi file melalui aplikasinya, lalu aktifkan kembali setelah tes.",
      "Compare reads and writes on the same drive. If safe, pause file sync through its app and restore it after the test.")),
    ("mixed", ("CPU dan disk sibuk bersamaan", "CPU and disk contention overlap"),
     ("Satu CPU logis mendekati batas saat disk lambat dan mengantre. Keduanya dapat menahan pekerjaan. Uji satu perubahan saja.",
      "A logical CPU is busy while the disk is slow and queued. Either can delay the task. Test one change at a time."),
     ("Di Performance timeline pilih Busiest logical CPU, lalu Jump to peak. Pada detik yang sama lihat latensi disk dan urutkan proses menurut CPU. Ulangi tanpa satu pekerjaan latar opsional.",
      "Choose Busiest logical CPU and Jump to peak. At that second check disk latency and sort by CPU. Repeat without one optional background job.")),
    ("gpu", ("Salah satu mesin GPU hampir penuh", "A GPU engine is near capacity"),
     ("Pengolahan video atau grafis bisa menjadi penghambat. Beban tinggi dapat normal saat rendering.", "Rendering or video work may be limiting the task. High demand can also be normal."),
     ("Lihat Busiest GPU engine saat jeda. Turunkan kualitas pratinjau satu tingkat tanpa mengubah file asli. Pulihkan sesudah tes.",
      "Check Busiest GPU engine during the pause. Reduce preview quality one level without changing the original. Restore it after testing.")),
    ("driver", ("CPU sibuk menangani perangkat", "Interrupt or deferred work"),
     ("Waktu penanganan interupsi atau DPC meningkat. Angka ini tidak mengidentifikasi driver tertentu.",
      "Interrupts or deferred work consumed CPU time. These counters cannot name the responsible driver."),
     ("Jika aman, coba tanpa satu aksesori opsional seperti webcam USB. Jangan cabut drive aktif, adaptor daya atau perangkat yang sedang digunakan.",
      "If safe, retest without one optional accessory such as a USB webcam. Leave active drives, power and essential devices connected.")),
]:
    path(key, "trace", title, cause, RECORD, action, COMPARE, TRACE)

path("unknown", "trace", ("Perlu pengamatan tambahan", "More evidence needed"),
     ("Gangguan singkat bisa terlewat. Data yang tidak terbaca belum membuktikan kondisi normal.",
      "Short pauses can be missed. Missing data cannot establish that everything is healthy."),
     ("Catat jam dan kegiatan saat gejala muncul. Periksa Scan coverage untuk data yang tidak tersedia.",
      "Note the time and activity. Check Scan coverage for unavailable data."), RECORD,
     ("Pilih waktu gangguan di timeline. Periksa apakah gejala muncul lagi dengan beban yang sama.",
      "Select the affected interval on the timeline. See whether the symptom recurs under the same load."), TRACE)

path("spike", "trace", ("Lonjakan singkat saat merekam", "Brief spike in the recording"),
     ("Beban sempat jauh lebih tinggi dari biasanya dalam rekaman ini. Membuka aplikasi juga bisa memicu lonjakan. Cocokkan waktunya dengan jeda yang Anda rasakan.",
      "A brief peak stood out from the rest of this run. Launching an app can also cause a spike. Check whether it coincided with a pause."),
     ("Di Performance timeline geser ke detik yang tercantum di atas. Bandingkan dengan dua detik sebelumnya dan sesudahnya jika tersedia.",
      "In Performance timeline, move to the second shown above. Compare with the two seconds on either side if available."),
     ("Catat pekerjaan saat itu. DPC dan IRQ menunjukkan waktu CPU untuk menangani perangkat. Keduanya belum menunjuk ke driver tertentu.",
      "Note the task at that moment. DPC and IRQ indicate CPU time spent handling device work. Neither identifies a specific driver."),
     RECORD,
     ("Periksa apakah lonjakan dan jeda muncul bersamaan saat langkah yang sama diulangi. Jika tidak, hindari mengubah pengaturan berdasarkan satu lonjakan.",
      "Check if the spike and pause coincide when you repeat that step. Avoid changing settings based on one isolated peak."), TRACE)
