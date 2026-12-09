# Sumber data penduduk BPS

Satu baris per tabel yang diketik ulang. `jenis_angka`: sensus, proyeksi, atau registrasi.

| Kabupaten | Tahun data | Jenis angka | Publikasi | Tahun terbit | Halaman / nomor tabel | Tautan |
| --- | --- | --- | --- | --- | --- | --- |
| Bekasi | 2015 | | | | | |
| Bekasi | 2020 | sensus | | | | |
| Karawang | 2015 | | | | | |
| Karawang | 2020 | sensus | | | | |

Total kabupaten dari publikasi yang sama diisi di `total_kabupaten.csv` (kolom `kabupaten,tahun,total`). `src/db.py` menolak membangun database kalau jumlah semua kecamatan tidak sama persis dengan angka itu.
