"""Jalur cepat: dari CSV yang sudah di-commit sampai semua output, tanpa akun Earth Engine.

    python -m src.pipeline

Menghasilkan di outputs/: metrik.csv, korelasi.csv, pencilan.csv, profil_kelompok.csv,
looker_export.csv, peta_pertumbuhan.html.
"""
from pathlib import Path

import pandas as pd

from src import analisis, db, metrik, visual

ROOT = Path(__file__).resolve().parents[1]

# Pasangan yang diuji (pertanyaan riset 3 dan 4). Semua di jendela inti ~2015 -> ~2020.
PASANGAN = [
    ("P3", "m4_tumbuh_cahaya_inti", "m6_delta_terbangun_pp"),
    ("P4", "m4_tumbuh_cahaya_inti", "m8_tumbuh_penduduk"),
    ("P4", "m6_delta_terbangun_pp", "m8_tumbuh_penduduk"),
    ("P4-sensitivitas", "m4b_tumbuh_cahaya_inti_2019", "m8_tumbuh_penduduk"),
]


def jalankan(root: Path = ROOT, n_kecamatan: int = 53, ks=(3, 4)) -> dict:
    root = Path(root)
    out = root / "outputs"
    out.mkdir(exist_ok=True)

    path_db = db.bangun_db(root, n_kecamatan=n_kecamatan)
    m = metrik.hitung_metrik(db.tabel_gabungan(path_db))
    m = m.merge(metrik.tren_tahunan(db.tabel_tren(path_db)), on="kode_kec", how="left")

    korelasi = pd.DataFrame([
        {"pertanyaan": p, "x": x, "y": y, **analisis.spearman_ci(m[x], m[y])} for p, x, y in PASANGAN
    ])
    pencilan = pd.concat([analisis.pencilan(m, x, y).assign(pasangan=f"{x} vs {y}") for _, x, y in PASANGAN[:3]])

    lengkap = m.dropna(subset=analisis.FITUR_KELOMPOK)
    hasil_k = [analisis.kelompokkan(lengkap, k) for k in ks if k < len(lengkap)]
    if hasil_k:
        terbaik = max(hasil_k, key=lambda h: h["silhouette"])
        # Nama kelompok diganti manual setelah melihat profilnya (minggu 6).
        m = m.merge(lengkap[["kode_kec"]].assign(kelompok=[f"Kelompok {i + 1}" for i in terbaik["label"]]),
                    on="kode_kec", how="left")
        pd.concat([h["profil"].assign(k=h["k"], silhouette=h["silhouette"], stabilitas_ari=h["stabilitas_ari"])
                   for h in hasil_k]).to_csv(out / "profil_kelompok.csv")

    m.to_csv(out / "metrik.csv", index=False)
    korelasi.to_csv(out / "korelasi.csv", index=False)
    pencilan.to_csv(out / "pencilan.csv", index=False)
    visual.ekspor_looker(m, out / "looker_export.csv")
    visual.peta_choropleth(m, root / "data" / "processed" / "kecamatan.geojson", out / "peta_pertumbuhan.html")
    return {"metrik": m, "korelasi": korelasi}


if __name__ == "__main__":
    hasil = jalankan()
    print(hasil["korelasi"][["pertanyaan", "x", "y", "rho", "ci_bawah", "ci_atas", "n"]].round(3).to_string(index=False))
