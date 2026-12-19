# Panduan CheckMyLaptop

CheckMyLaptop memeriksa laptop Windows setelah kamu memberi izin. Aplikasi membaca data yang tersedia, menghubungkan temuan yang berkaitan, dan menyarankan langkah pemeriksaan berikutnya.

[Unduh untuk Windows 11 x64](https://github.com/raiju365/CheckMyLaptop/releases/latest/download/CheckMyLaptop-Windows-x64.zip) · [Contoh laporan interaktif](https://github.com/raiju365/CheckMyLaptop/releases/latest/download/CheckMyLaptop-Sample.html)

## Mulai menggunakan aplikasi

1. Ekstrak seluruh isi ZIP, lalu buka `CheckMyLaptop.exe` dari folder hasil ekstraksi. Python sudah disertakan. Aplikasi belum ditandatangani secara digital. Periksa checksum ZIP di [halaman rilis](https://github.com/raiju365/CheckMyLaptop/releases/latest) sebelum menjalankannya. Coba **Try sample** untuk membuka rekaman simulasi tanpa membaca data laptop.
2. Untuk memeriksa laptop, klik **Scan laptop**, lalu setujui dialog izin untuk mulai. Di terminal, ketik `ALLOW` saat diminta atau jalankan `py -3 -m checkmylaptop --cli --allow`.
3. Baca **Diagnostic summary** untuk melihat bukti yang saling menguatkan dan langkah pemeriksaan berikutnya. Di **Measured performance**, kamu bisa melihat RAM tersedia, penggunaan memori committed, serta lima kelompok proses dengan penggunaan RAM terbesar di akhir scan. Angka per kelompok dapat mencakup memori yang dipakai bersama.
4. Periksa **Scan coverage**. Status **Partial** berarti hanya sebagian data berhasil terbaca. **Unavailable** berarti data pemeriksaan tersebut tidak tersedia.
5. Gunakan **Save report** untuk menyimpan laporan HTML, TXT, atau JSON. Baca dulu laporannya sebelum dibagikan ke teknisi.

## Membaca laporan tanpa memasang aplikasi

Unduh contoh laporan di atas dan buka file HTML di peramban. Pilih **Busiest logical CPU** lalu klik **Jump to peak**. Pada detik keempat, penggunaan satu prosesor logis mencapai 99,19%, sementara penggunaan CPU total hanya 46,30%. Geser penanda waktu untuk melihat aplikasi yang sibuk saat itu. Semua angka di contoh ini berasal dari simulasi.

Saat menyimpan rekaman asli sebagai HTML, pilih **Yes** untuk mengganti nama aplikasi dengan label seperti `App 01`. Di terminal, gunakan `py -3 -m checkmylaptop --record 30 --html rekaman.html --hide-apps` dari folder kode sumber. Opsi ini hanya menyamarkan nama di file HTML rekaman. Waktu dan pola aktivitas tetap terlihat. Keluaran terminal serta file JSON, TXT, dan CSV masih bisa memuat nama asli.

## Menelusuri laptop yang tiba-tiba lambat

Pilih durasi dan klik **Record performance**. Setelah memberi izin, ulangi kegiatan yang biasanya membuat laptop melambat. Tekan **Stop** untuk berhenti lebih awal. Perekaman dan pemindaian menyeluruh berjalan terpisah.

Di **Performance timeline**, pilih metrik dan klik grafik untuk melihat kelompok proses pada waktu tersebut. Coba bandingkan beban CPU total dengan **Busiest logical CPU**. Jika satu prosesor logis sibuk sementara yang lain ringan, beban CPU total bisa tetap terlihat rendah. Periksa juga aktivitas GPU, waktu respons tiap disk, memori, dan lalu lintas jaringan jika tersedia.

Di **Report**, median menunjukkan nilai tengah. P95 menunjukkan batas yang mencakup setidaknya 95% pembacaan. Simpan rekaman pertama sebagai JSON. Ubah satu hal, ulangi tugas yang sama, lalu klik **Compare** dan pilih rekaman pertama. Laporan akan menampilkan perubahan dari rekaman pertama ke rekaman saat ini. Gunakan perangkat dan mode daya yang sama.

Untuk merekam selama satu menit dari terminal, gunakan `py -3 -m checkmylaptop --record 60 --json awal.json --csv awal.csv`. Setelah membuat rekaman kedua, bandingkan dengan `py -3 -m checkmylaptop --compare awal.json akhir.json`. File CSV berisi pembacaan per waktu. Data demo dan data perangkat asli tidak dapat dibandingkan satu sama lain.

## Pemindaian menyeluruh

Riwayat startup mencakup hingga sepuluh catatan Windows jika tersedia. Pemeriksaan juga menampilkan tingkat keausan, lama pemakaian disk, dan suhu yang dilaporkan perangkat jika didukung.

Aplikasi mengambil delapan sampel performa sambil menjalankan pemeriksaan lain. Jika sampel menunjukkan beban berkelanjutan, aplikasi mengulangi pengukuran setelah pemeriksaan lain selesai untuk mengurangi pengaruh scan terhadap hasil.

Paket Windows menyertakan kolektor Go. Saat counter tersedia, **Measured performance** juga menampilkan kecepatan dan latensi baca/tulis gabungan semua disk. Latensi dihitung dari sampel saat disk aktif. Jika kolektor Go gagal membaca data wajib, aplikasi beralih ke PowerShell.

Aplikasi berfungsi sebagai pemeriksaan awal. Temuan membantu menentukan apa yang perlu diperiksa berikutnya. Gunakan diagnostik produsen atau bantuan teknisi untuk mengonfirmasi kerusakan sebelum mengganti komponen. Jika ada peringatan penyimpanan yang menyarankan pencadangan, dahulukan pencadangan file penting.

Untuk verifikasi komponen Windows secara menyeluruh, buka aplikasi dengan **Run as administrator**, centang **Verify Windows components**, lalu beri izin scan. Verifikasi bisa berjalan hingga 15 menit dan Windows dapat menulis log servis. Pemeriksaan tetap berjalan lokal tanpa mengirim laporan atau menjalankan perbaikan.

Sensor langsung CPU/GPU dan kipas, tes stabilitas, serta fungsi fisik layar, keyboard dan tiap port perlu diuji terpisah.
