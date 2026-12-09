"""Repo mini dengan data sintetis (bukan data asli) untuk menguji jalur cepat tanpa Earth Engine."""
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
N = 8  # kecamatan sintetis


def tulis_repo_sintetis(dst: Path) -> Path:
    shutil.copytree(ROOT / "sql", dst / "sql")
    (dst / "data" / "processed").mkdir(parents=True)
    (dst / "data" / "raw").mkdir(parents=True)
    rng = np.random.default_rng(0)

    fitur, cahaya, bangun, pend = [], [], [], []
    for i in range(N):
        kode = f"32160{i + 1}0" if i < 4 else f"32150{i - 3}0"
        kab = "Bekasi" if i < 4 else "Karawang"
        x0, y0 = 107.0 + 0.05 * i, -6.3
        fitur.append({
            "type": "Feature",
            "properties": {"kode_kec": kode, "nama_kec": f"Kec {i + 1}", "kabupaten": kab,
                           "luas_km2": 25.0, "centroid_lat": y0 + 0.02, "centroid_lon": x0 + 0.02,
                           "perbatasan": int(i == 0), "catatan": ""},
            "geometry": {"type": "Polygon", "coordinates": [[
                [x0, y0], [x0 + 0.04, y0], [x0 + 0.04, y0 + 0.04], [x0, y0 + 0.04], [x0, y0]]]},
        })
        laju = 0.02 + 0.03 * i
        for t in range(2014, 2025):
            cahaya.append({"kode_kec": kode, "tahun": t, "versi_vnl": "V21" if t <= 2021 else "V22",
                           "rad_sum": 100 * np.exp(laju * (t - 2014)) + rng.normal(0, 1),
                           "rad_mean": 5.0, "rad_mean_raw": 5.5, "cf_cvg_mean": 12.0})
        for t, f in [(2015, 1.0), (2020, 1 + laju * 3)]:
            b = 2e6 * f
            bangun.append({"kode_kec": kode, "tahun": t, "built_m2": b, "built_nres_m2": b * (0.1 + 0.05 * i)})
        for t, f, jenis in [(2015, 1.0, "proyeksi"), (2020, 1 + laju * 2, "sensus")]:
            pend.append({"kode_kec": kode, "tahun": t, "jumlah": int(50_000 * f),
                         "jenis_angka": jenis, "sumber": "sintetis untuk tes"})

    (dst / "data" / "processed" / "kecamatan.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": fitur}))
    pd.DataFrame(cahaya).to_csv(dst / "data" / "processed" / "cahaya_malam.csv", index=False)
    pd.DataFrame(bangun).to_csv(dst / "data" / "processed" / "terbangun.csv", index=False)
    p = pd.DataFrame(pend)
    p.to_csv(dst / "data" / "raw" / "penduduk_bps.csv", index=False)

    kab = p.assign(kabupaten=np.where(p["kode_kec"].str.startswith("3216"), "Bekasi", "Karawang"))
    kab.groupby(["kabupaten", "tahun"])["jumlah"].sum().rename("total").reset_index() \
       .to_csv(dst / "data" / "raw" / "total_kabupaten.csv", index=False)
    return dst


@pytest.fixture
def repo(tmp_path):
    return tulis_repo_sintetis(tmp_path)
