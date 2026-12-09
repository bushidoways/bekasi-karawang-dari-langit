-- Skema koridor.db. Dibangun ulang dari CSV oleh src/db.py, jangan diedit manual.

CREATE TABLE kecamatan (
    kode_kec      TEXT PRIMARY KEY,                -- kode wilayah BPS 7 digit
    nama_kec      TEXT NOT NULL,
    kabupaten     TEXT NOT NULL CHECK (kabupaten IN ('Bekasi', 'Karawang')),
    luas_km2      REAL NOT NULL CHECK (luas_km2 > 0),  -- dihitung di EPSG:32748
    centroid_lat  REAL NOT NULL,
    centroid_lon  REAL NOT NULL,
    perbatasan    INTEGER NOT NULL DEFAULT 0 CHECK (perbatasan IN (0, 1)),
    catatan       TEXT
);

CREATE TABLE cahaya_malam (
    kode_kec      TEXT NOT NULL REFERENCES kecamatan(kode_kec),
    tahun         INTEGER NOT NULL CHECK (tahun BETWEEN 2014 AND 2024),
    versi_vnl     TEXT NOT NULL CHECK (versi_vnl IN ('V21', 'V22')),
    rad_sum       REAL NOT NULL,   -- jumlah average_masked dalam poligon
    rad_mean      REAL NOT NULL,   -- rata-rata average_masked
    rad_mean_raw  REAL,            -- rata-rata band average (pembanding)
    cf_cvg_mean   REAL,            -- rata-rata observasi bebas awan
    PRIMARY KEY (kode_kec, tahun)
);

CREATE TABLE terbangun (
    kode_kec      TEXT NOT NULL REFERENCES kecamatan(kode_kec),
    tahun         INTEGER NOT NULL CHECK (tahun IN (2015, 2020)),
    built_m2      REAL NOT NULL CHECK (built_m2 >= 0),
    built_nres_m2 REAL NOT NULL CHECK (built_nres_m2 >= 0),
    PRIMARY KEY (kode_kec, tahun)
);

CREATE TABLE penduduk (
    kode_kec      TEXT NOT NULL REFERENCES kecamatan(kode_kec),
    tahun         INTEGER NOT NULL,
    jumlah        INTEGER NOT NULL CHECK (jumlah > 0),
    jenis_angka   TEXT NOT NULL CHECK (jenis_angka IN ('sensus', 'proyeksi', 'registrasi')),
    sumber        TEXT NOT NULL,
    PRIMARY KEY (kode_kec, tahun)
);
