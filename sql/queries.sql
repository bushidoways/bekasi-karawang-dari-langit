-- name: tabel_gabungan
-- Satu baris per kecamatan, semua sinyal di ujung-ujung jendela waktu.
-- Tiap tabel fakta dirangkum dulu di CTE-nya sendiri, baru di-join.
-- Kalau langsung join tiga tabel fakta, baris berlipat sebelum GROUP BY dan SUM jadi dobel.
WITH cahaya AS (
    SELECT kode_kec,
           AVG(CASE WHEN tahun BETWEEN 2014 AND 2016 THEN rad_sum END) AS cahaya_awal,   -- sekitar 2015
           AVG(CASE WHEN tahun BETWEEN 2019 AND 2021 THEN rad_sum END) AS cahaya_inti,   -- sekitar 2020
           AVG(CASE WHEN tahun = 2019 THEN rad_sum END)                AS cahaya_2019,   -- uji sensitivitas
           AVG(CASE WHEN tahun BETWEEN 2022 AND 2024 THEN rad_sum END) AS cahaya_akhir,  -- sekitar 2023
           COUNT(*)                                                   AS n_tahun_cahaya
    FROM cahaya_malam
    GROUP BY kode_kec
),
bangun AS (
    SELECT kode_kec,
           MAX(CASE WHEN tahun = 2015 THEN built_m2 END)      AS built_2015,
           MAX(CASE WHEN tahun = 2020 THEN built_m2 END)      AS built_2020,
           MAX(CASE WHEN tahun = 2020 THEN built_nres_m2 END) AS nres_2020
    FROM terbangun
    GROUP BY kode_kec
),
pend AS (
    SELECT kode_kec,
           MAX(CASE WHEN tahun = 2015 THEN jumlah END)      AS pend_2015,
           MAX(CASE WHEN tahun = 2020 THEN jumlah END)      AS pend_2020,
           MAX(CASE WHEN tahun = 2015 THEN jenis_angka END) AS jenis_pend_2015
    FROM penduduk
    GROUP BY kode_kec
)
SELECT k.kode_kec, k.nama_kec, k.kabupaten, k.luas_km2,
       k.centroid_lat, k.centroid_lon, k.perbatasan,
       c.cahaya_awal, c.cahaya_inti, c.cahaya_2019, c.cahaya_akhir, c.n_tahun_cahaya,
       b.built_2015, b.built_2020, b.nres_2020,
       p.pend_2015, p.pend_2020, p.jenis_pend_2015
FROM kecamatan k
LEFT JOIN cahaya c ON c.kode_kec = k.kode_kec
LEFT JOIN bangun b ON b.kode_kec = k.kode_kec
LEFT JOIN pend   p ON p.kode_kec = k.kode_kec
ORDER BY k.kode_kec;

-- name: cek_total_penduduk
-- Jumlah penduduk per kabupaten per tahun. Bandingkan dengan total di publikasi BPS.
SELECT k.kabupaten, p.tahun, SUM(p.jumlah) AS total, COUNT(*) AS n_kecamatan
FROM penduduk p
JOIN kecamatan k ON k.kode_kec = p.kode_kec
GROUP BY k.kabupaten, p.tahun
ORDER BY k.kabupaten, p.tahun;

-- name: tren_cahaya
-- Deret tahunan untuk M10 dan grafik tren.
SELECT kode_kec, tahun, versi_vnl, rad_sum, cf_cvg_mean
FROM cahaya_malam
ORDER BY kode_kec, tahun;
