"""Bangun data/koridor.db dari CSV + GeoJSON, lengkap dengan gerbang validasi. Dipakai notebook 04 dan pipeline."""
import json
import re
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def baca_query(nama: str, path: Path = ROOT / "sql" / "queries.sql") -> str:
    """Ambil satu query dari queries.sql berdasarkan penanda `-- name: <nama>`."""
    bagian = re.split(r"^-- name: (\w+)\s*$", path.read_text(), flags=re.M)
    query = dict(zip(bagian[1::2], bagian[2::2]))
    return query[nama]


def baca_kecamatan(path_geojson: Path) -> pd.DataFrame:
    fc = json.loads(Path(path_geojson).read_text())
    return pd.DataFrame([f["properties"] for f in fc["features"]])


def _cek(kondisi: bool, pesan: str):
    if not kondisi:
        raise ValueError(f"Gerbang validasi gagal: {pesan}")


def bangun_db(root: Path = ROOT, n_kecamatan: int = 53) -> Path:
    """Hapus dan bangun ulang koridor.db. Error kalau ada gerbang validasi yang gagal."""
    root = Path(root)
    proc, raw = root / "data" / "processed", root / "data" / "raw"

    kec = baca_kecamatan(proc / "kecamatan.geojson")
    kec["kode_kec"] = kec["kode_kec"].astype(str)
    cahaya = pd.read_csv(proc / "cahaya_malam.csv", dtype={"kode_kec": str})
    bangun = pd.read_csv(proc / "terbangun.csv", dtype={"kode_kec": str})
    pend = pd.read_csv(raw / "penduduk_bps.csv", dtype={"kode_kec": str})

    kode = set(kec["kode_kec"])
    _cek(len(kec) == n_kecamatan, f"{len(kec)} kecamatan, harusnya {n_kecamatan}")
    _cek(kec["kode_kec"].is_unique, "kode_kec ganda di kecamatan.geojson")
    for nama, df in [("cahaya_malam", cahaya), ("terbangun", bangun), ("penduduk", pend)]:
        asing = set(df["kode_kec"]) - kode
        _cek(not asing, f"{nama} punya kode_kec yang tidak ada di kecamatan: {sorted(asing)[:5]}")
    _cek(len(cahaya) == n_kecamatan * 11, f"cahaya_malam {len(cahaya)} baris, harusnya {n_kecamatan * 11}")
    _cek(not cahaya["rad_sum"].isna().any(), "cahaya_malam punya rad_sum kosong")
    _cek(len(bangun) == n_kecamatan * 2, f"terbangun {len(bangun)} baris, harusnya {n_kecamatan * 2}")
    _cek((bangun["built_nres_m2"] <= bangun["built_m2"] + 1e-6).all(), "built_nres_m2 > built_m2")
    luas = bangun.merge(kec[["kode_kec", "luas_km2"]], on="kode_kec")
    _cek((luas["built_m2"] <= luas["luas_km2"] * 1e6 * 1.001).all(), "luas bangunan melebihi luas kecamatan")
    _cek(pend["sumber"].fillna("").str.strip().ne("").all(), "ada baris penduduk tanpa sumber")

    path_db = root / "data" / "koridor.db"
    path_db.unlink(missing_ok=True)
    con = sqlite3.connect(path_db)
    try:
        con.execute("PRAGMA foreign_keys = ON")
        con.executescript((root / "sql" / "schema.sql").read_text())
        kolom_kec = ["kode_kec", "nama_kec", "kabupaten", "luas_km2", "centroid_lat",
                     "centroid_lon", "perbatasan", "catatan"]
        kec[kolom_kec].to_sql("kecamatan", con, if_exists="append", index=False)
        cahaya.to_sql("cahaya_malam", con, if_exists="append", index=False)
        bangun.to_sql("terbangun", con, if_exists="append", index=False)
        pend.to_sql("penduduk", con, if_exists="append", index=False)
        con.commit()
        _cek_total_penduduk(con, raw / "total_kabupaten.csv")
    except Exception:
        con.close()
        path_db.unlink(missing_ok=True)  # jangan tinggalkan db setengah jadi
        raise
    con.close()
    return path_db


def _cek_total_penduduk(con, path_total: Path):
    """Jumlah semua kecamatan harus sama persis dengan total kabupaten di publikasi BPS yang sama."""
    if not path_total.exists():
        return
    resmi = pd.read_csv(path_total).dropna()
    if resmi.empty:
        return
    hitung = pd.read_sql(baca_query("cek_total_penduduk"), con)
    banding = resmi.merge(hitung, on=["kabupaten", "tahun"], how="left", suffixes=("_bps", "_hitung"))
    salah = banding[banding["total_bps"] != banding["total_hitung"]]
    _cek(salah.empty, f"total penduduk tidak cocok dengan BPS (cari salah ketik):\n{salah}")


def tabel_gabungan(path_db: Path = ROOT / "data" / "koridor.db") -> pd.DataFrame:
    with sqlite3.connect(path_db) as con:
        return pd.read_sql(baca_query("tabel_gabungan"), con)


def tabel_tren(path_db: Path = ROOT / "data" / "koridor.db") -> pd.DataFrame:
    with sqlite3.connect(path_db) as con:
        return pd.read_sql(baca_query("tren_cahaya"), con)
