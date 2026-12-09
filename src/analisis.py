"""Korelasi dan pengelompokan (BLUEPRINT bagian 8)."""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

FITUR_KELOMPOK = [
    "m1_kepadatan_cahaya_awal",
    "m4_tumbuh_cahaya_inti",
    "m5_pct_terbangun_2020",
    "m6_delta_terbangun_pp",
    "m7_porsi_nonhunian",
    "m8_tumbuh_penduduk",
]


def spearman_ci(x, y, n_boot: int = 1000, seed: int = 42) -> dict:
    """Spearman rho + p-value + interval kepercayaan bootstrap 95%. Baris dengan NaN dibuang."""
    d = pd.DataFrame({"x": x, "y": y}).dropna()
    x, y = d["x"].to_numpy(), d["y"].to_numpy()
    rho, p = spearmanr(x, y)
    rng = np.random.default_rng(seed)
    boots = [spearmanr(x[i], y[i])[0] for i in (rng.integers(0, len(x), len(x)) for _ in range(n_boot))]
    lo, hi = np.nanpercentile(boots, [2.5, 97.5])
    return {"rho": rho, "p": p, "ci_bawah": lo, "ci_atas": hi, "n": len(x)}


def pencilan(m: pd.DataFrame, x: str, y: str, n: int = 3) -> pd.DataFrame:
    """Kecamatan yang peringkatnya paling tidak sejalan antar dua metrik. Bahan catatan_validasi.md."""
    selisih = (m[x].rank() - m[y].rank()).abs()
    return m.assign(selisih_peringkat=selisih).nlargest(n, "selisih_peringkat")[
        ["kode_kec", "nama_kec", x, y, "selisih_peringkat"]]


def kelompokkan(m: pd.DataFrame, k: int, fitur=FITUR_KELOMPOK, n_seed: int = 50) -> dict:
    """K-means dengan banyak seed. Pilih silhouette terbaik, lalu ukur stabilitasnya.

    stabilitas = rata-rata adjusted Rand index antara label terbaik dan 5 seed lain.
    Di bawah 0,7 berarti kelompoknya tidak stabil, dan itu ditulis jujur di README.
    """
    X = StandardScaler().fit_transform(m[fitur])
    hasil = []
    for s in range(n_seed):
        label = KMeans(n_clusters=k, n_init=10, random_state=s).fit_predict(X)
        hasil.append((silhouette_score(X, label), s, label))
    skor, seed_terbaik, label = max(hasil, key=lambda t: t[0])
    lain = [h[2] for h in hasil if h[1] != seed_terbaik][:5]
    stabil = float(np.mean([adjusted_rand_score(label, l) for l in lain]))
    profil = m.assign(kelompok=label).groupby("kelompok")[list(fitur)].median()
    profil["n_kecamatan"] = np.bincount(label)
    return {"k": k, "silhouette": skor, "stabilitas_ari": stabil, "label": label, "profil": profil}
