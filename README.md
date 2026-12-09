# Bekasi–Karawang dari Langit

> **[Temuan utama dalam satu kalimat, diisi setelah analisis minggu 5–6.]**

<!-- ![Peta pertumbuhan cahaya malam per kecamatan](outputs/peta_pertumbuhan.png) -->

Pertumbuhan 53 kecamatan di koridor Kabupaten Bekasi–Karawang selama 2014–2024, dibaca dari cahaya malam (VIIRS) dan area terbangun (GHSL), lalu diuji terhadap data penduduk BPS.

[Dashboard](#) · [Peta interaktif](#) · [Studi kasus](#)

## Kenapa ini penting

_[2–3 kalimat: data resmi tingkat kecamatan terbit tahunan dan sering terlambat, satelit merekam tiap tahun.]_

## Konteks

_[Dua paragraf sejarah koridor: dari lahan pertanian ke kawasan industri dan perumahan.]_

## Data dan metode

| Data | Sumber | Resolusi | Periode |
| --- | --- | --- | --- |
| Cahaya malam VIIRS VNL V2.1 + V2.2 (`average_masked`) | Earth Observation Group, via Google Earth Engine | ~464 m | 2014–2024 |
| Area terbangun GHS-BUILT-S R2023A (total + non-hunian) | JRC Komisi Eropa, via Google Earth Engine | 100 m | 2015, 2020 |
| Batas kecamatan ADM3 | BPS, via HDX | poligon | terbaru |
| Penduduk per kecamatan | BPS, *Kabupaten Bekasi/Karawang Dalam Angka* | tabel | 2015, 2020 |

Tiga keputusan metode yang perlu diketahui pembaca:

1. **Jendela waktu disejajarkan.** Perbandingan antar sinyal memakai ~2015 → ~2020, satu-satunya periode yang dimiliki ketiga sumber. Cahaya malam di tiap ujung dirata-rata tiga tahun (2014–16 dan 2019–21) supaya anomali satu tahun, termasuk PSBB 2020, tidak menentukan hasil.
2. **Pertumbuhan diukur dalam log, bukan persen.** Dengan persen, kecamatan paling gelap selalu tampak paling cepat tumbuh (0,3 → 0,9 = +200%). Dipakai `ln(akhir+1) − ln(awal+1)` plus selisih absolut per km².
3. **Spearman dengan interval bootstrap.** 53 kecamatan, distribusi tidak normal; yang diuji kesamaan urutan, bukan hubungan linear.

## Temuan

### 1. Siapa yang tumbuh paling cepat
### 2. Apakah cahaya dan bangunan searah
### 3. Apakah satelit sejalan dengan data penduduk
### 4. Tipe kecamatan
### Satu hal yang tidak cocok

_[Diambil dari [docs/catatan_validasi.md](docs/catatan_validasi.md).]_

## Batasan

| Boleh diklaim | Tidak boleh diklaim |
| --- | --- |
| Kecamatan A makin terang dan makin terbangun dibanding B | Penduduk kecamatan A makin sejahtera |
| Sinyal satelit dan data penduduk BPS berkorelasi sekian | Pembangunan tol menyebabkan pertumbuhan |
| Ada beberapa tipe pertumbuhan yang terlihat dari data | Semua rumah tangga di kecamatan tumbuh merata |
| Hasil ini konsisten dengan pengetahuan lapangan | Model ini akurat untuk wilayah lain |

Catatan data: penduduk 2015 adalah angka proyeksi BPS, 2020 hasil Sensus Penduduk. Cahaya dari Kota Bekasi dan DKI bisa meluber ke kecamatan perbatasan (ditandai kolom `perbatasan`). Area terbangun hanya punya dua titik waktu.

## Menjalankan ulang

**Jalur cepat** (tanpa akun Earth Engine, memakai CSV hasil olahan yang sudah ada di repo):

```bash
pip install -r requirements.txt
python -m src.pipeline
```

Hasilnya di `outputs/`: `metrik.csv`, `korelasi.csv`, `pencilan.csv`, `profil_kelompok.csv`, `looker_export.csv`, `peta_pertumbuhan.html`.

**Jalur penuh** (menarik ulang data satelit): butuh akun Google Earth Engine non-komersial. Jalankan notebook `00`–`03` di Google Colab, lalu `04`–`06`.

**Tes:**

```bash
pytest
```

## Struktur

```text
data/raw/          penduduk BPS hasil ketik ulang + total kabupaten untuk validasi
data/processed/    batas kecamatan dan hasil zonal statistics (di-commit, dasar jalur cepat)
notebooks/         00 uji dataset · 01 batas · 02 cahaya · 03 bangunan · 04 BPS · 05 analisis · 06 visual
sql/               skema database dan query gabungan
src/               logika yang dipakai notebook dan pipeline
tests/             tes dengan data sintetis
outputs/           peta, grafik, CSV untuk dashboard
docs/              catatan validasi dan tangkapan layar cek lapangan
```

## Sumber data dan lisensi

Kode: MIT. Data milik penerbitnya masing-masing: Earth Observation Group, Payne Institute for Public Policy (VIIRS VNL); Joint Research Centre, Komisi Eropa (GHSL); Badan Pusat Statistik (batas wilayah via HDX, data penduduk).
