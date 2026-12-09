"""Peta dan ekspor dashboard.

Masalah yang diselesaikan: Looker Studio hanya mengenal jenis wilayah bawaan
(negara, provinsi, kabupaten level 2, kota, kode pos, alamat, lat/long). Kecamatan
Indonesia tidak ada di daftar itu, dan lat/long hanya bisa jadi peta gelembung.
Jadi pembagiannya:
- peta choropleth kecamatan -> folium (HTML statis, bisa dipasang di website)
- peringkat, scatter, filter, peta gelembung centroid -> Looker Studio dari looker_export.csv
"""
import json
from pathlib import Path

import folium
import pandas as pd

# Nama kolom untuk pembaca awam. Dashboard dan tooltip tidak menampilkan kode metrik.
LABEL = {
    "nama_kec": "Kecamatan",
    "kabupaten": "Kabupaten",
    "m3_tumbuh_cahaya_panjang": "Pertumbuhan cahaya malam 2015–2023 (log)",
    "m2_delta_cahaya_per_km2": "Tambahan cahaya malam per km²",
    "m4_tumbuh_cahaya_inti": "Pertumbuhan cahaya malam 2015–2020 (log)",
    "m6_delta_terbangun_pp": "Tambahan area terbangun 2015–2020 (poin %)",
    "m7_porsi_nonhunian": "Porsi bangunan non-hunian 2020",
    "m8_tumbuh_penduduk": "Pertumbuhan penduduk 2015–2020 (log)",
    "m9_kepadatan_penduduk": "Kepadatan penduduk 2020 (jiwa/km²)",
    "m10_tren_cahaya_per_tahun": "Tren cahaya malam per tahun",
    "kelompok": "Tipe kecamatan",
}


def peta_choropleth(m: pd.DataFrame, path_geojson: Path, path_html: Path,
                    kolom: str = "m3_tumbuh_cahaya_panjang") -> Path:
    """Choropleth folium per kecamatan, tooltip memuat metrik utama dalam bahasa manusia."""
    fc = json.loads(Path(path_geojson).read_text())
    tampil = [c for c in LABEL if c in m.columns]
    per_kode = m.set_index("kode_kec")[tampil].round(3).to_dict("index")
    for f in fc["features"]:
        f["properties"].update(per_kode.get(str(f["properties"]["kode_kec"]), {}))

    peta = folium.Map(location=[m["centroid_lat"].mean(), m["centroid_lon"].mean()],
                      zoom_start=10, tiles="OpenStreetMap")  # CartoDB kini butuh API key
    folium.Choropleth(
        geo_data=fc, data=m, columns=["kode_kec", kolom], key_on="feature.properties.kode_kec",
        fill_color="YlOrRd", fill_opacity=0.75, line_opacity=0.4, legend_name=LABEL[kolom],
        nan_fill_color="#cccccc",
    ).add_to(peta)
    folium.GeoJson(
        fc, style_function=lambda _: {"fillOpacity": 0, "weight": 0},
        tooltip=folium.GeoJsonTooltip(fields=tampil, aliases=[LABEL[c] for c in tampil]),
    ).add_to(peta)
    Path(path_html).parent.mkdir(parents=True, exist_ok=True)
    peta.save(str(path_html))
    return Path(path_html)


def ekspor_looker(m: pd.DataFrame, path_csv: Path) -> Path:
    """CSV untuk Looker Studio (lewat Google Sheets).

    Kolom `lokasi` berformat "lat,lon": set jenis field-nya ke Geo > Latitude, Longitude
    di Looker Studio supaya bisa jadi peta gelembung.
    """
    keluar = m.copy()
    keluar["lokasi"] = keluar["centroid_lat"].round(5).astype(str) + "," + keluar["centroid_lon"].round(5).astype(str)
    kolom = ["kode_kec", "lokasi"] + [c for c in LABEL if c in keluar.columns]
    keluar = keluar[kolom].rename(columns=LABEL)
    Path(path_csv).parent.mkdir(parents=True, exist_ok=True)
    keluar.to_csv(path_csv, index=False)
    return Path(path_csv)
