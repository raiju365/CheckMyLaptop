# Cara cek kesehatan laptop Windows 11

Mulai dari keluhan yang paling terasa. Kalau baterai cepat habis, periksa kapasitasnya. Kalau laptop tersendat saat membuka aplikasi, rekam aktivitas pada waktu yang sama. Hasilnya akan lebih mudah ditafsirkan jika kamu tahu kapan masalah muncul.

## Cek baterai tanpa memasang aplikasi

Buka PowerShell, lalu jalankan dua perintah berikut. Windows akan membuat laporan baterai di folder pengguna dan membukanya di peramban.

```powershell
powercfg /batteryreport /output "$env:USERPROFILE\battery-report.html"
Start-Process "$env:USERPROFILE\battery-report.html"
```

Di bagian **Installed batteries**, bagi angka **Full charge capacity** dengan **Design capacity**, lalu kalikan 100. Contohnya, 31.000 mWh dibagi 50.000 mWh menghasilkan 62%. Artinya, perkiraan kapasitas penuh baterai saat ini sekitar 62% dari kapasitas awal.

Pengaturan batas pengisian, kecerahan layar, dan beban aplikasi juga memengaruhi waktu pemakaian. Jika baterai menggembung, hentikan pemakaian dan hubungi layanan resmi.

## Periksa SSD dan ruang penyimpanan

Buka **Settings**, pilih **System**, lalu **Storage** untuk melihat sisa ruang. Untuk memeriksa status drive, gunakan perintah berikut di PowerShell.

```powershell
Get-PhysicalDisk | Select-Object FriendlyName, MediaType, HealthStatus, OperationalStatus
```

Jika muncul peringatan dan file mulai sulit dibuka, utamakan pencadangan. Sebagian perangkat tidak menyediakan semua data kesehatan drive. Kolom kosong berarti datanya belum diketahui.

## Cari penyebab laptop lambat

1. Unduh ZIP CheckMyLaptop untuk Windows x64, ekstrak seluruh folder, lalu buka **CheckMyLaptop.exe**. Aplikasi belum ditandatangani secara digital. Periksa checksum di halaman rilis.
2. Pilih **Try sample** untuk mempelajari grafik dengan data simulasi. Pilihan ini tidak membaca data laptopmu.
3. Untuk memeriksa laptop sendiri, pilih **Scan laptop** dan baca **Diagnostic summary**. Periksa juga **Scan coverage** untuk mengetahui pemeriksaan yang tidak lengkap.
4. Jika keluhannya muncul saat menjalankan aplikasi tertentu, pilih **Record performance** selama 30 detik dan ulangi kegiatan yang biasanya membuat laptop melambat.
5. Buka **Performance timeline**, pilih waktu ketika laptop tersendat, lalu bandingkan penggunaan CPU, aktivitas GPU, memori dan latensi disk.

## Simpan hasil untuk dibandingkan

Simpan rekaman pertama sebagai JSON, ubah satu hal, lalu ulangi pekerjaan yang sama. Pilih **Compare** dan buka rekaman pertama. Untuk dibaca di peramban, pilih **Save report** dan simpan sebagai HTML. Nama aplikasi bisa disamarkan untuk salinan HTML rekaman. Periksa isinya sebelum membagikan file.

[Panduan lengkap CheckMyLaptop](https://github.com/raiju365/CheckMyLaptop/blob/main/docs/panduan-id.md) · [Unduhan dan checksum](https://github.com/raiju365/CheckMyLaptop/releases/latest)
