# Panduan CheckMyLaptop

CheckMyLaptop memeriksa laptop Windows setelah kamu memberi izin. Aplikasi membaca data yang tersedia, menghubungkan temuan yang berkaitan, dan menyarankan langkah pemeriksaan berikutnya.

[Unduh untuk Windows 11 x64](https://github.com/raiju365/CheckMyLaptop/releases/latest/download/CheckMyLaptop-Windows-x64.zip) · [Contoh laporan interaktif](https://github.com/raiju365/CheckMyLaptop/releases/latest/download/CheckMyLaptop-Sample.html)

## Mulai menggunakan aplikasi

1. Ekstrak seluruh isi ZIP, lalu buka `CheckMyLaptop.exe` dari folder hasil ekstraksi. Python sudah disertakan. Aplikasi belum ditandatangani secara digital. Periksa checksum ZIP di [halaman rilis](https://github.com/raiju365/CheckMyLaptop/releases/latest) sebelum menjalankannya. Coba **Try sample** untuk membuka rekaman simulasi tanpa membaca data laptop.
2. Untuk memeriksa laptop, klik **Scan laptop**, lalu setujui dialog izin untuk mulai. Di terminal, ketik `ALLOW` saat diminta atau jalankan `py -3 -m checkmylaptop --cli --allow`.
3. Buka **Repair guide · Panduan** untuk mengikuti langkah perbaikan. Di tab **Report**, baca **Diagnostic summary** untuk melihat bukti yang saling menguatkan dan langkah pemeriksaan berikutnya. Di **Measured performance**, kamu bisa melihat RAM tersedia, penggunaan memori committed, serta lima kelompok proses dengan penggunaan RAM terbesar di akhir scan. Angka per kelompok dapat mencakup memori yang dipakai bersama.
4. Periksa **Scan coverage**. Status **Partial** berarti hanya sebagian data berhasil terbaca. **Unavailable** berarti data pemeriksaan tersebut tidak tersedia.
5. Gunakan **Save report** untuk menyimpan laporan HTML, TXT, atau JSON. Baca dulu laporannya sebelum dibagikan ke teknisi.

## Mengikuti panduan perbaikan

1. Setelah **Scan laptop**, buka **Repair guide · Panduan**. Pilih temuan atau tulis keluhan singkat, misalnya “layar sering berkedip”, lalu klik **Telusuri**. Keluhan diproses di laptop. Jika hasil pemeriksaan belum menjelaskan penyebabnya, pilih gejala yang paling mirip.
2. Baca bukti di bawah judul. Jika ada risiko kehilangan data, utamakan keselamatan dan file penting. Kalau drive menghilang, sulit dibaca atau berbunyi tidak wajar, hentikan penggunaan dan minta bantuan pemulihan data.
3. Ikuti langkah bernomor satu per satu. Tombol **Rujukan** membuka penjelasan Microsoft. Di bagian **Cara mengecek**, lihat apa yang perlu dibandingkan untuk mengetahui apakah masalahnya sudah teratasi.
4. Pilih **Teratasi** jika keluhannya hilang. Jika belum, pilih **Masih bermasalah** untuk melihat langkah alternatif dan membuka pilihan **Cari servis**.

### Jika laptop sering mati

Ketik **laptop sering mati** dan klik **Telusuri**, atau pilih **Mati atau restart sendiri**. Pilih kondisi yang kamu ingat dari kejadian terakhir. Kalau belum yakin, klik **Belum yakin**. Panduan akan membantumu memeriksa riwayat Windows. Kamu bisa memilih **Ubah jawaban** tanpa scan ulang. Jangan sengaja membuat laptop mati lagi untuk mengujinya.

Jika ada peringatan mendesak dari hasil pemeriksaan, tangani dulu risiko tersebut. Jawabanmu hanya menentukan saran awal dan tidak ditambahkan sebagai temuan kerusakan.

### Jika laptop macet

Misalnya, laptop macet saat banyak tab terbuka. Jika sisa RAM sedikit bersamaan dengan aktivitas baca dan antrean disk, Windows mungkin sedang bekerja keras memindahkan data ke memori. Simpan pekerjaan, tutup satu aplikasi yang kamu kenal, lalu ulangi tugas yang sama. Bila tes memori Windows justru pernah mencatat kesalahan, panduan akan memprioritaskan pemeriksaan RAM. Dua kondisi ini perlu penanganan berbeda.

Untuk gangguan singkat, pilih **Record performance** selama 30 detik sambil mengulangi aktivitas yang memicu jeda. Buka panduan dan cocokkan waktu lonjakan dengan waktu gangguan. Simpan rekaman untuk perbandingan.

Dari folder kode sumber, kamu juga bisa mencoba simulasi dengan `py -3 -m checkmylaptop --demo --guide id`. Laporan HTML menyediakan panduan dalam dua bahasa.

## Mencari tempat servis

Periksa merek yang dipilih aplikasi. Jika merek belum terdeteksi, pilih sendiri dari daftar. Kamu bisa mencari berdasarkan kota tanpa memberi izin lokasi perangkat.

- **Situs produsen** membuka halaman dukungan merek jika tersedia. Untuk Acer dan Advan, **Cari kota** dapat membaca alamat dari direktori Indonesia setelah kamu menyetujuinya. Nama kota disaring di laptop. Daftar yang bisa dibaca aplikasi mungkin hanya sebagian.
- **Maps terdekat** biasanya membuka Google Maps di peramban. Google menggunakan izin lokasi peramban. Pencarian kota merek lain membagikan merek dan area ke Google setelah kamu setujui.
- Jika pengelola memasang kunci Google Places, aplikasi meminta izin terpisah sebelum membaca lokasi Windows satu kali. Google menerima merek dan koordinat yang dibulatkan hingga dua angka desimal. Layanan ini bisa dikenakan biaya. Laporan dan keluhan tidak ikut dikirim.

Cocokkan alamat dengan direktori resmi dan telepon cabang sebelum berangkat. Pastikan cabang menangani model perangkat dan garansimu. Hasil Google Maps saja belum menjamin tempat tersebut merupakan servis resmi.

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
