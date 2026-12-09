import pandas as pd
import pytest

from src import db, pipeline
from tests.conftest import N


def test_db_dibangun_dan_join_tidak_melipat(repo):
    path = db.bangun_db(repo, n_kecamatan=N)
    g = db.tabel_gabungan(path)
    assert len(g) == N
    assert (g["n_tahun_cahaya"] == 11).all()  # join 3 tabel fakta tidak melipatgandakan baris
    c = pd.read_csv(repo / "data/processed/cahaya_malam.csv", dtype={"kode_kec": str})
    satu = c[(c.kode_kec == g.kode_kec[0]) & c.tahun.between(2014, 2016)]["rad_sum"].mean()
    assert g["cahaya_awal"][0] == pytest.approx(satu)


def test_total_penduduk_salah_ketik_ditolak(repo):
    p = repo / "data/raw/penduduk_bps.csv"
    df = pd.read_csv(p, dtype={"kode_kec": str})
    df.loc[0, "jumlah"] += 10  # simulasi salah ketik
    df.to_csv(p, index=False)
    with pytest.raises(ValueError, match="total penduduk"):
        db.bangun_db(repo, n_kecamatan=N)
    assert not (repo / "data/koridor.db").exists()  # db setengah jadi dihapus


def test_kode_asing_ditolak(repo):
    p = repo / "data/processed/terbangun.csv"
    df = pd.read_csv(p, dtype={"kode_kec": str})
    df.loc[0, "kode_kec"] = "3275010"  # Kota Bekasi, di luar cakupan
    df.to_csv(p, index=False)
    with pytest.raises(ValueError, match="tidak ada di kecamatan"):
        db.bangun_db(repo, n_kecamatan=N)


def test_jalur_cepat_menghasilkan_semua_output(repo):
    hasil = pipeline.jalankan(repo, n_kecamatan=N, ks=(3,))
    for f in ["metrik.csv", "korelasi.csv", "pencilan.csv", "profil_kelompok.csv",
              "looker_export.csv", "peta_pertumbuhan.html"]:
        assert (repo / "outputs" / f).exists(), f
    # Data sintetis: laju cahaya, bangunan, penduduk sama-sama naik sesuai i, jadi harus berkorelasi positif.
    assert (hasil["korelasi"].query("pertanyaan != 'P4-sensitivitas'")["rho"] > 0.8).all()
    looker = pd.read_csv(repo / "outputs/looker_export.csv")
    assert looker["lokasi"].str.match(r"^-?\d+\.\d+,-?\d+\.\d+$").all()
    assert "Tipe kecamatan" in looker.columns
