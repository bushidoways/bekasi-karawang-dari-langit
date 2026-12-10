# Panduan 01 · Batas kecamatan, dari nol

Tujuan sesi ini: punya satu file peta berisi 53 kecamatan (23 Kabupaten Bekasi + 30 Kabupaten Karawang), lengkap dengan luas dan titik tengahnya. File itu jadi "cetakan" untuk semua data satelit di langkah berikutnya.

Waktu: sekitar 2 sesi malam. Yang dibutuhkan: akun Google (sama dengan Colab), akun GitHub, koneksi internet yang cukup untuk mengunduh file puluhan sampai ratusan MB.

---

## Bagian 1 · Pahami dulu apa yang dikerjakan

Data satelit itu bentuknya **raster**: grid kotak-kotak, tiap kotak punya angka (misalnya terang cahaya). Batas kecamatan itu **vektor**: garis-garis yang membentuk poligon. Supaya bisa bilang "Kecamatan Cikarang Selatan cahayanya sekian", kita butuh poligon kecamatannya dulu, baru angka kotak-kotak di dalam poligon itu dijumlahkan.

Data poligon resmi untuk seluruh Indonesia disediakan HDX (portal data kemanusiaan PBB), sumbernya dari BPS. Isinya ribuan kecamatan se-Indonesia. Tugas kita: ambil, saring jadi 53, hitung luasnya.

Kenapa disaring pakai **kode**, bukan nama: kata "Bekasi" juga cocok ke Kota Bekasi, yang tidak termasuk proyek ini. Kode BPS Kabupaten Bekasi `3216`, Kabupaten Karawang `3215`, Kota Bekasi `3275`. Kode tidak bisa salah ejaan.

---

## Bagian 2 · Unduh data batas dari HDX

1. Buka https://data.humdata.org/dataset/cod-ab-idn di browser.
2. Di bagian **Data and Resources**, cari file yang mengandung batas administrasi Indonesia dalam format **SHP** (shapefile), biasanya berupa file `.zip`. Kalau ada pilihan per level, ambil yang **adm3**. Kalau cuma ada satu zip berisi semua level, ambil zip itu.
3. Klik **Download**. Tunggu sampai selesai. Jangan diekstrak.
4. Catat nama file zip-nya persis, termasuk huruf besar-kecil.

Kalau halaman HDX meminta isi nama/email sebelum unduh, itu opsional. Boleh dilewati.

---

## Bagian 3 · Taruh zip di Google Drive

Kenapa Drive, bukan langsung unggah ke Colab: file yang diunggah langsung ke Colab hilang setiap kali Colab ditutup. Di Drive, file tetap ada, jadi tidak perlu unggah ulang.

1. Buka https://drive.google.com.
2. Klik **+ Baru → Folder baru**, beri nama persis: `bekasi-karawang`
3. Buka folder itu, klik **+ Baru → Upload file**, pilih zip dari Bagian 2.
4. Tunggu sampai upload selesai (ada tanda centang di pojok kanan bawah).

---

## Bagian 4 · Buka notebook 01 di Colab

1. Buka tautan ini:
   https://colab.research.google.com/github/bushidoways/bekasi-karawang-dari-langit/blob/main/notebooks/01_batas_wilayah.ipynb
2. Notebook terdiri dari sel-sel bernama **Langkah A** sampai **Langkah G**. Jalankan satu per satu dari atas: klik sel, lalu tekan **Shift + Enter**.
3. Jangan pakai "Run all" untuk notebook ini, karena ada sel yang harus kamu isi dulu.

---

## Bagian 5 · Jalankan sel satu per satu

### Langkah A · clone repo
Tidak perlu diubah. Tunggu sampai selesai (1–2 menit). Selesai kalau ada tulisan `/content/bekasi-karawang-dari-langit`.

### Langkah B · sambungkan Google Drive
Akan muncul jendela izin Google. Pilih akun yang sama dengan tempat kamu upload zip, lalu izinkan.
Hasilnya daftar isi folder `bekasi-karawang`. Nama zip kamu harus terlihat di situ.

Kalau muncul `No such file or directory`: nama foldernya beda. Cek ejaan di Drive, harus persis `bekasi-karawang`.

### Langkah C · lihat isi zip
Ganti `ISI_NAMA_FILE.zip` dengan nama zip dari Langkah B (biarkan tanda kutipnya), lalu jalankan.
Hasilnya daftar file di dalam zip. Cari baris yang berakhiran `.shp` dan namanya mengandung `adm3`. Salin namanya persis, termasuk nama folder kalau ada (misalnya `folder/idn_admbnda_adm3_xxx.shp`).

### Langkah D · baca file dan lihat kolomnya
Ganti `ISI_NAMA_FILE_ADM3.shp` dengan nama dari Langkah C, lalu jalankan. Sel ini butuh waktu agak lama (bisa beberapa menit) karena membaca seluruh kecamatan se-Indonesia.

Hasilnya ada tiga:
- jumlah baris (ribuan, itu jumlah kecamatan se-Indonesia),
- daftar nama kolom,
- tabel 5 baris pertama.

Dari tabel itu, cari dua kolom:
- **kolom kode kecamatan**: isinya mirip `ID3216010` atau angka panjang yang diawali kode provinsi. Biasanya namanya `ADM3_PCODE`.
- **kolom nama kecamatan**: isinya nama seperti `Cikarang Selatan`. Biasanya `ADM3_EN`.

### Langkah E · cek awal
Kalau nama kolom di Langkah D sama dengan yang tertulis (`ADM3_PCODE` dan `ADM3_EN`), langsung jalankan. Kalau beda, ganti dulu.

Yang harus muncul:
```
Bekasi      23
Karawang    30
```
plus tabel nama kecamatan. Baca tabel itu sekilas: apakah nama-namanya kamu kenal? Kalau ada nama dari Kota Bekasi (Bekasi Barat, Rawalumbu, dll.), berarti kodenya salah baca, laporkan.

Kalau jumlahnya bukan 23 dan 30, **berhenti di sini**. Salin hasil sel ini dan kirim untuk dibahas. Bisa jadi ada pemekaran kecamatan atau versi data yang berbeda, dan itu dicatat, bukan dipaksa lolos.

### Langkah F · saring dan tampilkan peta
Jalankan saja. Hasilnya:
- tabel jumlah dan total luas per kabupaten,
- peta interaktif, Bekasi dan Karawang beda warna.

Cek kewajaran luas: total luas Kabupaten Bekasi dan Kabupaten Karawang bisa dibandingkan dengan angka di publikasi *Kabupaten Bekasi Dalam Angka* / *Kabupaten Karawang Dalam Angka* (bab Geografi). Selisih di bawah 5% itu wajar, karena cara mengukur garis pantai dan batas bisa beda.

Arahkan kursor ke beberapa kecamatan di peta. Kolom `perbatasan = 1` artinya kecamatan itu menempel ke wilayah di luar dua kabupaten (Kota Bekasi, DKI, Bogor, Purwakarta, Subang; laut tidak dihitung). Cocokkan dengan pengetahuanmu.

### Langkah G · simpan dan unduh
Jalankan. Browser akan mengunduh file `kecamatan.geojson` ke folder Unduhan laptop.

---

## Bagian 6 · Simpan hasil ke GitHub

Ada dua hal yang harus masuk GitHub: file GeoJSON dan notebook-nya.

**File GeoJSON** (ini yang sering terlewat, karena "Save to GitHub" di Colab hanya menyimpan notebook, bukan file data):
1. Buka https://github.com/bushidoways/bekasi-karawang-dari-langit/tree/main/data/processed
2. Klik **Add file → Upload files**.
3. Seret `kecamatan.geojson` dari folder Unduhan.
4. Di kotak bawah, tulis pesan: `Tambah batas 53 kecamatan`
5. Klik **Commit changes**.

**Notebook:**
1. Di Colab, **File → Save a copy in GitHub**.
2. Pilih repo `bushidoways/bekasi-karawang-dari-langit`, branch `main`, path `notebooks/01_batas_wilayah.ipynb`.
3. Klik **OK**.

---

## Bagian 7 · Tanda selesai

Centang semua sebelum lanjut ke cahaya malam:

- [ ] Langkah E menunjukkan Bekasi 23, Karawang 30
- [ ] Peta di Langkah F tampil, tidak ada kecamatan dari Kota Bekasi
- [ ] Total luas dua kabupaten dekat dengan angka *Dalam Angka*
- [ ] `data/processed/kecamatan.geojson` ada di GitHub
- [ ] Notebook 01 dengan hasilnya tersimpan di GitHub
- [ ] Catatan di sel paling bawah notebook terisi (ejaan nama yang beda, kecamatan perbatasan yang aneh)

---

## Kalau error

| Pesan | Artinya | Yang dilakukan |
| --- | --- | --- |
| `No such file or directory` | Nama folder atau file salah | Cek ejaan persis di Drive dan di hasil Langkah C |
| `KeyError: 'ADM3_PCODE'` | Nama kolom beda | Lihat daftar kolom di Langkah D, isi `KOL_KODE` dan `KOL_NAMA` |
| `Jumlah kecamatan {...}, harusnya {...}` | Jumlah tidak 23/30 | Kirim hasil Langkah E untuk dibahas |
| `AttributeError: ... union_all` | Versi geopandas lama | Jalankan `!pip install -U geopandas`, lalu **Runtime → Restart session**, ulang dari Langkah A |
| Colab putus / "Runtime disconnected" | Terlalu lama diam | Ulang dari Langkah A. Zip di Drive tetap aman |

Untuk error lain: salin baris paling bawah pesan error (yang diawali nama error, misalnya `ValueError: ...`) dan kirim.
