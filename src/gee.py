"""Tarik data satelit dari Google Earth Engine. Hanya dipakai notebook 00-03 (jalur penuh).

Masalah yang diselesaikan di sini: koleksi VIIRS annual terpecah dua versi.
Katalog GEE menyebut V2.1 berisi 2013-2021 dan V2.2 berisi 2022 ke atas, jadi
memakai V2.2 saja tidak memberi 11 tahun. Tiap tahun diambil dari satu versi
yang jelas (lihat VERSI_PER_TAHUN), dan tahun yang hilang bikin error, bukan diam-diam bolong.
"""
import ee
import numpy as np
import pandas as pd

TAHUN_CAHAYA = list(range(2014, 2025))
TAHUN_BANGUN = [2015, 2020]
SKALA_VIIRS = 463.83  # ukuran piksel asli koleksi, meter
SKALA_GHSL = 100

KOLEKSI = {
    "V21": "NOAA/VIIRS/DNB/ANNUAL_V21",
    "V22": "NOAA/VIIRS/DNB/ANNUAL_V22",
}
# Satu tahun hanya diambil dari satu versi, supaya tidak ada duplikat kalau koleksinya tumpang tindih.
VERSI_PER_TAHUN = {t: ("V21" if t <= 2021 else "V22") for t in TAHUN_CAHAYA}

BAND_CAHAYA = ["average_masked", "average", "cf_cvg"]


def cek_tahun_tersedia() -> pd.DataFrame:
    """Daftar tahun yang benar-benar ada di tiap koleksi. Jalankan pertama kali sebelum apa pun."""
    baris = []
    for versi, aset in KOLEKSI.items():
        tahun = (ee.ImageCollection(aset)
                 .aggregate_array("system:time_start")
                 .map(lambda t: ee.Date(t).get("year"))
                 .getInfo())
        baris += [{"versi": versi, "tahun": t} for t in tahun]
    return pd.DataFrame(baris).sort_values(["tahun", "versi"]).reset_index(drop=True)


def citra_cahaya(tahun: int) -> ee.Image:
    """Satu citra tahunan dari versi yang ditetapkan. Error kalau tahunnya tidak ada."""
    versi = VERSI_PER_TAHUN[tahun]
    col = ee.ImageCollection(KOLEKSI[versi]).filterDate(f"{tahun}-01-01", f"{tahun + 1}-01-01")
    n = col.size().getInfo()
    if n != 1:
        raise ValueError(f"Tahun {tahun} di {versi}: ditemukan {n} citra, harusnya 1. Cek cek_tahun_tersedia().")
    return col.first().select(BAND_CAHAYA)


def tren_area(geom: ee.Geometry) -> pd.DataFrame:
    """Rata-rata cahaya per tahun untuk satu area kecil. Dipakai uji malam pertama (notebook 00)."""
    baris = []
    for t in TAHUN_CAHAYA:
        nilai = citra_cahaya(t).reduceRegion(ee.Reducer.mean(), geom, SKALA_VIIRS).getInfo()
        baris.append({
            "tahun": t,
            "versi_vnl": VERSI_PER_TAHUN[t],
            "cahaya_bersih": nilai.get("average_masked"),
            "cahaya_mentah": nilai.get("average"),
            "obs_bebas_awan": nilai.get("cf_cvg"),
        })
    return pd.DataFrame(baris)


def _ke_df(fc: ee.FeatureCollection) -> pd.DataFrame:
    # shortcut: getInfo dibatasi 5000 fitur; di sini 53 per panggilan, aman. Pakai Export.table kalau unitnya ribuan.
    return pd.DataFrame([f["properties"] for f in fc.getInfo()["features"]])


def zonal_cahaya(kecamatan: ee.FeatureCollection) -> pd.DataFrame:
    """Tabel cahaya_malam: satu baris per kecamatan per tahun, siap jadi data/processed/cahaya_malam.csv."""
    # Citra multi-band + reducer gabungan menghasilkan kolom <band>_<reducer>, misal average_masked_sum.
    reducer = ee.Reducer.mean().combine(ee.Reducer.sum(), sharedInputs=True)
    potongan = []
    for t in TAHUN_CAHAYA:
        fc = citra_cahaya(t).reduceRegions(kecamatan.select(["kode_kec"]), reducer, SKALA_VIIRS)
        df = _ke_df(fc)
        df["tahun"] = t
        df["versi_vnl"] = VERSI_PER_TAHUN[t]
        potongan.append(df)
    df = pd.concat(potongan, ignore_index=True).rename(columns={
        "average_masked_sum": "rad_sum",
        "average_masked_mean": "rad_mean",
        "average_mean": "rad_mean_raw",
    })
    return df[["kode_kec", "tahun", "versi_vnl", "rad_sum", "rad_mean", "rad_mean_raw", "cf_cvg_mean"]]


def zonal_terbangun(kecamatan: ee.FeatureCollection) -> pd.DataFrame:
    """Tabel terbangun: luas bangunan total dan non-hunian (m2), epoch 2015 dan 2020."""
    potongan = []
    for t in TAHUN_BANGUN:
        img = ee.Image(f"JRC/GHSL/P2023A/GHS_BUILT_S/{t}").select(["built_surface", "built_surface_nres"])
        df = _ke_df(img.reduceRegions(kecamatan.select(["kode_kec"]), ee.Reducer.sum(), SKALA_GHSL))
        df["tahun"] = t
        potongan.append(df)
    df = pd.concat(potongan, ignore_index=True).rename(columns={
        "built_surface": "built_m2",
        "built_surface_nres": "built_nres_m2",
    })
    return df[["kode_kec", "tahun", "built_m2", "built_nres_m2"]]


def cek_sambungan_versi(cahaya: pd.DataFrame, ambang: float = 0.5) -> pd.DataFrame:
    """Kecamatan yang cahayanya meloncat di 2021->2022 (pergantian V2.1 ke V2.2).

    Loncatan di atas `ambang` (selisih log) dicatat ke docs/catatan_validasi.md.
    Kalau banyak kecamatan meloncat searah, itu artefak versi, bukan pertumbuhan.
    """
    p = cahaya.pivot(index="kode_kec", columns="tahun", values="rad_sum")
    loncat = np.log1p(p[2022]) - np.log1p(p[2021])
    return loncat[loncat.abs() > ambang].rename("loncatan_log_2021_2022").reset_index()
