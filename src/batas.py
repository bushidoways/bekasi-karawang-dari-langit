"""Batas kecamatan dari HDX (ADM3) -> data/processed/kecamatan.geojson. Dipakai notebook 01.

Saring pakai kode wilayah BPS, bukan nama: "Bekasi" juga cocok ke Kota Bekasi (3275),
sedangkan proyek ini hanya Kabupaten Bekasi (3216) dan Kabupaten Karawang (3215).
"""
import geopandas as gpd

KODE_KAB = {"3216": "Bekasi", "3215": "Karawang"}
JUMLAH_KEC = {"Bekasi": 23, "Karawang": 30}
CRS_METER = "EPSG:32748"  # UTM 48S, satuan meter, untuk luas dan centroid


def siapkan_kecamatan(path_adm3: str, kol_kode: str = "ADM3_PCODE", kol_nama: str = "ADM3_EN",
                      toleransi_m: float = 50) -> gpd.GeoDataFrame:
    """Baca shapefile/GeoJSON ADM3, saring 53 kecamatan, hitung luas dan centroid.

    Nama kolom kode/nama tergantung rilis HDX; cek dulu `gpd.read_file(path).columns`.
    """
    g = gpd.read_file(path_adm3)
    g["kode_kec"] = g[kol_kode].astype(str).str.replace(r"\D", "", regex=True)  # "ID3216010" -> "3216010"
    g = g[g["kode_kec"].str[:4].isin(KODE_KAB)].copy()
    g["kabupaten"] = g["kode_kec"].str[:4].map(KODE_KAB)
    g["nama_kec"] = g[kol_nama].str.strip()

    jumlah = g["kabupaten"].value_counts().to_dict()
    assert jumlah == JUMLAH_KEC, f"Jumlah kecamatan {jumlah}, harusnya {JUMLAH_KEC}. Cek pemekaran/kode."
    assert g["kode_kec"].is_unique, "Ada kode_kec ganda"

    meter = g.to_crs(CRS_METER)
    g["luas_km2"] = meter.area / 1e6
    centroid = meter.centroid.to_crs("EPSG:4326")
    g["centroid_lat"], g["centroid_lon"] = centroid.y, centroid.x

    # Kecamatan yang menyentuh wilayah di luar dua kabupaten (Kota Bekasi, DKI, dll.) rawan luberan cahaya.
    semua = gpd.read_file(path_adm3).to_crs(CRS_METER)
    semua["kode"] = semua[kol_kode].astype(str).str.replace(r"\D", "", regex=True)
    luar = semua[~semua["kode"].str[:4].isin(KODE_KAB)].union_all()
    # buffer 1 m supaya celah digitasi antar poligon tidak bikin "tidak bersentuhan"
    g["perbatasan"] = meter.buffer(1).intersects(luar).astype(int).values
    g["catatan"] = ""

    # Sederhanakan geometri supaya GeoJSON kecil dan muat diunggah ke Earth Engine.
    g["geometry"] = meter.simplify(toleransi_m).to_crs("EPSG:4326").values
    kolom = ["kode_kec", "nama_kec", "kabupaten", "luas_km2", "centroid_lat", "centroid_lon",
             "perbatasan", "catatan", "geometry"]
    return g[kolom].sort_values("kode_kec").reset_index(drop=True)
