import numpy as np
import pandas as pd
import pytest

from src.metrik import hitung_metrik, tren_tahunan, tumbuh_log


def test_tumbuh_log_terdefinisi_di_nol():
    assert tumbuh_log(0, 0) == 0
    assert np.isfinite(tumbuh_log(0, 5))


def test_kecamatan_gelap_tidak_otomatis_juara():
    # Masalah persentase: 0,3 -> 0,9 = +200%, sedangkan 100 -> 200 = +100%.
    gelap, terang = tumbuh_log(0.3, 0.9), tumbuh_log(100, 200)
    assert (0.9 / 0.3 - 1) > (200 / 100 - 1)  # persentase memilih yang gelap
    assert terang > gelap                      # pertumbuhan log tidak


def test_hitung_metrik_nilai_diketahui():
    g = pd.DataFrame([{
        "kode_kec": "1", "luas_km2": 10.0,
        "cahaya_awal": 100.0, "cahaya_inti": 150.0, "cahaya_2019": 140.0, "cahaya_akhir": 200.0,
        "built_2015": 1e6, "built_2020": 2e6, "nres_2020": 5e5,
        "pend_2015": 1000, "pend_2020": 1100,
    }])
    m = hitung_metrik(g).iloc[0]
    assert m["m2_delta_cahaya_per_km2"] == pytest.approx(10.0)
    assert m["m5_pct_terbangun_2015"] == pytest.approx(10.0)  # 1 km2 dari 10 km2
    assert m["m6_delta_terbangun_pp"] == pytest.approx(10.0)
    assert m["m7_porsi_nonhunian"] == pytest.approx(0.25)
    assert m["m8_tumbuh_penduduk"] == pytest.approx(np.log(1.1))


def test_porsi_nonhunian_kosong_kalau_tidak_ada_bangunan():
    g = pd.DataFrame([{"kode_kec": "1", "luas_km2": 1.0, "cahaya_awal": 0, "cahaya_inti": 0,
                       "cahaya_2019": 0, "cahaya_akhir": 0, "built_2015": 0, "built_2020": 0,
                       "nres_2020": 0, "pend_2015": 10, "pend_2020": 10}])
    assert np.isnan(hitung_metrik(g).iloc[0]["m7_porsi_nonhunian"])


def test_tren_tahan_satu_pencilan():
    tahun = np.arange(2014, 2025)
    rad = np.expm1(0.1 * (tahun - 2014) + 3)
    rad[6] = rad[6] * 0.3  # anjlok satu tahun, misal PSBB 2020
    m10 = tren_tahunan(pd.DataFrame({"kode_kec": "1", "tahun": tahun, "rad_sum": rad}))
    assert m10.iloc[0]["m10_tren_cahaya_per_tahun"] == pytest.approx(0.1, abs=0.01)
