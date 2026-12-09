"""Metrik M1-M10 (BLUEPRINT bagian 5).

Dua masalah metode yang diselesaikan di sini:

1. Jendela waktu disejajarkan. Semua perbandingan antar sinyal (cahaya, bangunan,
   penduduk) memakai jendela inti ~2015 -> ~2020, karena hanya di situ ketiganya ada.
   Cahaya di ujung-ujungnya dirata-rata 3 tahun (2014-16 dan 2019-21) supaya satu tahun
   anomali, termasuk PSBB 2020, tidak menentukan peringkat. Jendela 2014-16 -> 2022-24
   hanya dipakai untuk cerita tren cahaya.
2. Persentase pertumbuhan diganti pertumbuhan log ln(akhir+1) - ln(awal+1), ditambah
   selisih absolut per km2. Persentase membuat kecamatan paling gelap selalu juara
   (0,3 -> 0,9 = +200%).
"""
import numpy as np
import pandas as pd
from scipy.stats import theilslopes


def tumbuh_log(awal, akhir):
    """ln(akhir+1) - ln(awal+1). Tetap terdefinisi saat awal = 0."""
    return np.log1p(akhir) - np.log1p(awal)


def hitung_metrik(g: pd.DataFrame) -> pd.DataFrame:
    """g = hasil query `tabel_gabungan` (sql/queries.sql). Mengembalikan g + kolom m1..m9."""
    m = g.copy()
    A = m["luas_km2"]
    m["m1_kepadatan_cahaya_awal"] = m["cahaya_awal"] / A
    m["m2_delta_cahaya_per_km2"] = (m["cahaya_akhir"] - m["cahaya_awal"]) / A
    m["m3_tumbuh_cahaya_panjang"] = tumbuh_log(m["cahaya_awal"], m["cahaya_akhir"])
    m["m4_tumbuh_cahaya_inti"] = tumbuh_log(m["cahaya_awal"], m["cahaya_inti"])
    m["m4b_tumbuh_cahaya_inti_2019"] = tumbuh_log(m["cahaya_awal"], m["cahaya_2019"])  # uji sensitivitas PSBB
    m["m5_pct_terbangun_2015"] = m["built_2015"] / (A * 1e6) * 100
    m["m5_pct_terbangun_2020"] = m["built_2020"] / (A * 1e6) * 100
    m["m6_delta_terbangun_pp"] = m["m5_pct_terbangun_2020"] - m["m5_pct_terbangun_2015"]
    m["m7_porsi_nonhunian"] = (m["nres_2020"] / m["built_2020"]).where(m["built_2020"] > 0)
    m["m8_tumbuh_penduduk"] = np.log(m["pend_2020"]) - np.log(m["pend_2015"])
    m["m9_kepadatan_penduduk"] = m["pend_2020"] / A
    return m


def tren_tahunan(tren: pd.DataFrame) -> pd.DataFrame:
    """M10: kemiringan Theil-Sen ln(rad_sum+1) per tahun. Tahan terhadap 1-2 tahun pencilan."""
    def kemiringan(d):
        d = d.dropna(subset=["rad_sum"])
        if len(d) < 3:
            return np.nan
        return theilslopes(np.log1p(d["rad_sum"]), d["tahun"])[0]
    return (tren.groupby("kode_kec")[["tahun", "rad_sum"]]
                .apply(kemiringan)
                .rename("m10_tren_cahaya_per_tahun")
                .reset_index())


def peringkat(m: pd.DataFrame, kolom: str, n: int = 10) -> pd.DataFrame:
    """n teratas dan n terbawah untuk satu metrik, untuk tabel README."""
    urut = m.sort_values(kolom, ascending=False)[["kode_kec", "nama_kec", "kabupaten", kolom]]
    return pd.concat([urut.head(n).assign(posisi="teratas"), urut.tail(n).assign(posisi="terbawah")])
