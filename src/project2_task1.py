"""
Module src/project2_task1.py
Fungsi perhitungan Task 1 (Ide C: konsultasi sponsorship konferensi), UAS Project 2.

Semua fungsi hanya menghitung (tanpa print dan grafik). Notebook
`notebooks/UASProject-task1.ipynb` memanggil fungsi-fungsi ini, menampilkan tabel dan
grafik, lalu menyimpan CSV ke `output/project2/task1/`.

Masukan utama:
- `df`   : hasil filter bersama Task 0 (satu baris = satu paper)
- `long` : df.explode("author_id")[["author_id", "venue_key", "year"]].drop_duplicates()
           (satu baris = satu penulis unik per venue per tahun)

Keputusan default (kesepakatan kelompok, bisa diubah lewat argumen):
- rentang analisis 2015-2025 (filter bersama: 2015 <= year <= 2025)
- kandidat = 30 konferensi dengan paper terbanyak pada 2025
- konferensi dua tahunan (biennial): retensi dihitung t -> t+2, CAGR memakai tahun aktif
- penulis baru dihitung mulai 2017; Jaccard, lift, dan greedy memakai penulis tahun 2025
"""

from __future__ import annotations

import re
from itertools import combinations, islice as itertools_islice
from typing import Dict, List, Optional, Sequence, Set

import numpy as np
import pandas as pd

END_YEAR = 2025
START_YEAR = 2015
NEW_AUTHOR_FROM = 2017


# ---------------------------------------------------------------------------
# T1-01 Kandidat
# ---------------------------------------------------------------------------
def select_candidates(df: pd.DataFrame, long: pd.DataFrame, year: int = END_YEAR, top_n: int = 30) -> pd.DataFrame:
    """Konferensi dengan jumlah paper terbanyak pada `year`.
    Jumlah paper dihitung dari `df` (bukan `long`, karena `long` sudah dideduplikasi per penulis)."""
    papers = df.loc[df["year"] == year].groupby("venue_key").size().rename("papers")
    authors = long.loc[long["year"] == year].groupby("venue_key")["author_id"].nunique().rename("unique_authors")
    names = df.drop_duplicates("venue_key").set_index("venue_key")["venue_name"]
    out = (
        pd.concat([papers, authors], axis=1)
        .sort_values(["papers", "unique_authors"], ascending=False)
        .head(top_n)
        .reset_index()
        .rename(columns={"index": "venue_key"})
    )
    out.insert(1, "venue_name", out["venue_key"].map(names))
    out.insert(0, "rank", np.arange(1, len(out) + 1))
    out["papers"] = out["papers"].astype(int)
    out["unique_authors"] = out["unique_authors"].astype(int)
    return out


# ---------------------------------------------------------------------------
# T1-02 Pertumbuhan
# ---------------------------------------------------------------------------
def yearly_counts(df: pd.DataFrame, long: pd.DataFrame, venues: Sequence[str],
                  start: int = START_YEAR, end: int = END_YEAR) -> pd.DataFrame:
    """Paper dan penulis unik per venue per tahun (tahun tanpa paper diisi 0)."""
    d = df[df["venue_key"].isin(venues) & df["year"].between(start, end)]
    l = long[long["venue_key"].isin(venues) & long["year"].between(start, end)]
    papers = d.groupby(["venue_key", "year"]).size().rename("papers")
    authors = l.groupby(["venue_key", "year"])["author_id"].nunique().rename("unique_authors")
    grid = pd.MultiIndex.from_product([list(venues), range(start, end + 1)], names=["venue_key", "year"])
    out = pd.concat([papers, authors], axis=1).reindex(grid, fill_value=0).fillna(0).astype(int)
    return out.reset_index()


def active_years(yearly: pd.DataFrame) -> Dict[str, List[int]]:
    """Tahun ketika venue punya paper."""
    act = yearly[yearly["papers"] > 0]
    return {v: sorted(g["year"].tolist()) for v, g in act.groupby("venue_key")}


def is_biennial(years: List[int]) -> bool:
    """Dua tahunan: minimal 3 tahun aktif dan semua jarak antartahun aktif = 2 (contoh: ECCV, ICCV)."""
    return len(years) >= 3 and all(b - a == 2 for a, b in zip(years, years[1:]))


def cagr(v_start: float, v_end: float, n_years: int) -> float:
    """CAGR = (nilai akhir / nilai awal)^(1/jumlah tahun) - 1. NaN jika tidak terdefinisi."""
    if n_years <= 0 or v_start <= 0:
        return np.nan
    return (v_end / v_start) ** (1.0 / n_years) - 1.0


def growth_table(yearly: pd.DataFrame, end: int = END_YEAR) -> pd.DataFrame:
    """CAGR paper dan penulis unik per venue, dari tahun aktif pertama sampai tahun aktif terakhir <= end.
    Kolom start_year/end_year/n_years menunjukkan dasar hitung, agar venue yang mulai setelah 2015
    (misalnya ICLR, CoRL) atau dua tahunan tidak tampak menyusut karena nilai 0."""
    act = active_years(yearly)
    rows = []
    for v, yrs in act.items():
        yrs = [y for y in yrs if y <= end]
        g = yearly[yearly["venue_key"] == v].set_index("year")
        s, e = yrs[0], yrs[-1]
        n = e - s
        rows.append({
            "venue_key": v,
            "start_year": s,
            "end_year": e,
            "n_years": n,
            "biennial": is_biennial(yrs),
            "papers_start": int(g.at[s, "papers"]),
            "papers_end": int(g.at[e, "papers"]),
            "authors_start": int(g.at[s, "unique_authors"]),
            "authors_end": int(g.at[e, "unique_authors"]),
            "cagr_papers": cagr(g.at[s, "papers"], g.at[e, "papers"], n),
            "cagr_authors": cagr(g.at[s, "unique_authors"], g.at[e, "unique_authors"], n),
        })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# T1-03 Retensi
# ---------------------------------------------------------------------------
def _author_sets(long: pd.DataFrame, venues: Sequence[str]) -> Dict[tuple, Set[str]]:
    l = long[long["venue_key"].isin(venues)]
    return {k: set(g["author_id"]) for k, g in l.groupby(["venue_key", "year"])}


def retention(long: pd.DataFrame, yearly: pd.DataFrame, venues: Sequence[str], end: int = END_YEAR) -> pd.DataFrame:
    """Retensi = |A(v,t) ∩ A(v,t+lag)| / |A(v,t)|.
    lag = 1, atau 2 untuk venue dua tahunan (jika tidak, retensinya selalu 0)."""
    sets = _author_sets(long, venues)
    act = active_years(yearly)
    rows = []
    for v in venues:
        yrs = [y for y in act.get(v, []) if y <= end]
        lag = 2 if is_biennial(yrs) else 1
        for t in yrs:
            t2 = t + lag
            if t2 > end or (v, t2) not in sets:
                continue
            a, b = sets[(v, t)], sets[(v, t2)]
            rows.append({
                "venue_key": v, "year_t": t, "year_next": t2, "lag": lag,
                "authors_t": len(a), "retained": len(a & b), "retention": len(a & b) / len(a),
            })
    return pd.DataFrame(rows)


def retention_summary(ret: pd.DataFrame) -> pd.DataFrame:
    """Rata-rata retensi per venue dan retensi pasangan tahun terakhir."""
    last = ret.sort_values("year_t").groupby("venue_key").tail(1).set_index("venue_key")
    out = ret.groupby("venue_key").agg(
        retention_mean=("retention", "mean"),
        n_pairs=("retention", "size"),
        lag=("lag", "first"),
    )
    out["retention_last"] = last["retention"]
    out["retention_last_pair"] = last["year_t"].astype(str) + "->" + last["year_next"].astype(str)
    return out.reset_index()


# ---------------------------------------------------------------------------
# T1-04 Penulis baru
# ---------------------------------------------------------------------------
def new_author_share(long: pd.DataFrame, venues: Sequence[str],
                     from_year: int = NEW_AUTHOR_FROM, end: int = END_YEAR) -> pd.DataFrame:
    """Proporsi penulis baru = penulis di v pada t yang belum pernah publikasi di v sebelumnya / total penulis v pada t.

    Setiap venue butuh dua tahun data sebagai pembanding sebelum penulis bisa disebut 'baru'.
    Untuk venue yang ada sejak 2015, perhitungan mulai 2017 (`from_year`). Untuk venue yang baru muncul
    di data setelah 2015 (misalnya ICLR mulai 2017), perhitungan mulai dari tahun aktif ketiganya;
    tanpa aturan ini, tahun pertama venue tersebut selalu bernilai 100%.
    'Sebelumnya' tetap hanya bisa dilihat sampai 2015 (awal data), jadi nilai masih sedikit berlebih."""
    l = long[long["venue_key"].isin(venues) & (long["year"] <= end)]
    first = l.groupby(["venue_key", "author_id"])["year"].min().rename("first_year")
    l = l.join(first, on=["venue_key", "author_id"])
    venue_years = l.groupby("venue_key")["year"].unique().map(sorted)
    start = venue_years.map(lambda ys: max(from_year, ys[2]) if len(ys) >= 3 else np.inf)
    l = l[l["year"] >= l["venue_key"].map(start)].copy()
    l["is_new"] = l["first_year"].eq(l["year"])
    out = l.groupby(["venue_key", "year"]).agg(
        authors=("author_id", "size"),
        new_authors=("is_new", "sum"),
    ).reset_index()
    out["new_share"] = out["new_authors"] / out["authors"]
    return out


# ---------------------------------------------------------------------------
# T1-05 Irisan antarkonferensi
# ---------------------------------------------------------------------------
def jaccard_pairs(long: pd.DataFrame, venues: Sequence[str], year: int = END_YEAR) -> pd.DataFrame:
    """Jaccard |A ∩ B| / |A ∪ B| untuk semua pasangan kandidat pada satu tahun,
    plus proporsi arah (|A ∩ B| / |A| dan |A ∩ B| / |B|) dan lift.

    Lift = P(A ∩ B) / (P(A) P(B)) = |A ∩ B| N / (|A| |B|), dengan N = semua penulis unik pada `year`
    setelah filter bersama (semua venue, bukan hanya kandidat). Lift > 1 berarti dua komunitas
    berbagi penulis lebih banyak daripada jika penulis memilih venue secara acak.
    `long` harus berisi semua venue agar N benar."""
    yl = long[long["year"] == year]
    n_universe = yl["author_id"].nunique()
    l = yl[yl["venue_key"].isin(venues)]
    sets = {v: set(g["author_id"]) for v, g in l.groupby("venue_key")}
    rows = []
    for a, b in combinations(sorted(sets), 2):
        inter = len(sets[a] & sets[b])
        union = len(sets[a] | sets[b])
        rows.append({
            "venue_a": a, "venue_b": b, "year": year,
            "authors_a": len(sets[a]), "authors_b": len(sets[b]),
            "overlap": inter, "jaccard": inter / union if union else np.nan,
            "share_a_in_b": inter / len(sets[a]), "share_b_in_a": inter / len(sets[b]),
            "lift": inter * n_universe / (len(sets[a]) * len(sets[b])),
            "n_universe": n_universe,
        })
    return pd.DataFrame(rows).sort_values("jaccard", ascending=False).reset_index(drop=True)


_RULE_RE = re.compile(r"^\{(.*)\}\s*->\s*\{(.*)\}$")


def parse_rules(rules: pd.DataFrame) -> pd.DataFrame:
    """Memecah kolom rule_keys ('{a, b} -> {c}') menjadi daftar antecedent dan consequent."""
    parts = rules["rule_keys"].str.strip().str.extract(_RULE_RE)
    out = rules.copy()
    out["antecedent"] = parts[0].map(lambda s: tuple(x.strip() for x in s.split(",")))
    out["consequent"] = parts[1].map(lambda s: tuple(x.strip() for x in s.split(",")))
    out["n_items"] = out["antecedent"].map(len) + out["consequent"].map(len)
    return out


def rule_lookup(rules_parsed: pd.DataFrame, a: str, b: str) -> Optional[pd.Series]:
    """Aturan 1 -> 1 dari a ke b, jika ada."""
    m = rules_parsed[(rules_parsed["antecedent"] == (a,)) & (rules_parsed["consequent"] == (b,))]
    return m.iloc[0] if len(m) else None


def attach_rules(pairs: pd.DataFrame, rules_parsed: pd.DataFrame) -> pd.DataFrame:
    """Menambahkan lift dan confidence aturan Task 5 (1 -> 1, dua arah) ke tabel Jaccard.
    Kosong jika aturan tidak lolos ambang Task 5 (min_support 0,1%, min_confidence 50%)."""
    out = pairs.copy()
    lift, conf_ab, conf_ba = [], [], []
    for a, b in zip(out["venue_a"], out["venue_b"]):
        r_ab, r_ba = rule_lookup(rules_parsed, a, b), rule_lookup(rules_parsed, b, a)
        lift.append(r_ab["lift"] if r_ab is not None else (r_ba["lift"] if r_ba is not None else np.nan))
        conf_ab.append(r_ab["confidence"] if r_ab is not None else np.nan)
        conf_ba.append(r_ba["confidence"] if r_ba is not None else np.nan)
    out["rule_lift_task5"] = lift
    out["rule_conf_a_to_b_task5"] = conf_ab
    out["rule_conf_b_to_a_task5"] = conf_ba
    return out


def check_gemini_claims(rules_new: pd.DataFrame, rules_old: Optional[pd.DataFrame],
                        long_tubes_new: pd.DataFrame, long_tubes_old: Optional[pd.DataFrame],
                        long_filtered: pd.DataFrame, end: int = END_YEAR) -> pd.DataFrame:
    """Mencocokkan angka yang dikutip Gemini dengan dua snapshot.

    rules_new / long_tubes_new : dasar Tubes 1 pada snapshot dblp-2026-12-01 (author-based, 2015-2025, tanpa filter bersama)
    rules_old / long_tubes_old : dasar Tubes 1 pada snapshot dblp-2025-12-01 (data asal angka Gemini). Boleh None.
    long_filtered              : penulis-venue setelah filter bersama (2015-end).

    Jika nilai snapshot lama cocok dengan angka Gemini, selisih dengan snapshot baru berasal dari pembaruan data,
    bukan dari kesalahan Gemini."""
    def rule_val(rules, a, b, col, both_directions=True):
        if rules is None:
            return np.nan
        r = rule_lookup(rules, a, b)
        if r is None and both_directions:
            r = rule_lookup(rules, b, a)
        return float(r[col]) if r is not None else np.nan

    def overlap(l, a, b):
        if l is None:
            return np.nan
        sa = set(l.loc[l["venue_key"] == a, "author_id"])
        sb = set(l.loc[l["venue_key"] == b, "author_id"])
        return float(len(sa & sb))

    rows = [
        ("lift ECOC-OFC", 81.81, lambda r: rule_val(r, "ecoc", "ofc", "lift")),
        ("lift CoRL-ICRA", 35.56, lambda r: rule_val(r, "corl", "icra", "lift")),
        ("confidence ICCV -> CVPR (%)", 69.5, lambda r: rule_val(r, "iccv", "cvpr", "confidence", False) * 100),
    ]
    out = [{"klaim": k, "angka_gemini": g, "snapshot_2025_dasar_tubes1": f(rules_old),
            "snapshot_2026_dasar_tubes1": f(rules_new), "snapshot_2026_filter_bersama": np.nan}
           for k, g, f in rows]
    out.append({"klaim": "irisan penulis ICLR-NeurIPS", "angka_gemini": 15503.0,
                "snapshot_2025_dasar_tubes1": overlap(long_tubes_old, "iclr", "nips"),
                "snapshot_2026_dasar_tubes1": overlap(long_tubes_new, "iclr", "nips"),
                "snapshot_2026_filter_bersama": overlap(long_filtered, "iclr", "nips")})
    out = pd.DataFrame(out)

    def verdict(r):
        old, new, g = r["snapshot_2025_dasar_tubes1"], r["snapshot_2026_dasar_tubes1"], r["angka_gemini"]
        old_ok = not np.isnan(old) and abs(old - g) / g < 0.01
        new_ok = abs(new - g) / g < 0.05
        if old_ok and new_ok:
            return "cocok; masih berlaku di snapshot 2026"
        if old_ok:
            return "cocok dengan snapshot 2025; berubah karena pembaruan data"
        if np.isnan(old):
            return "snapshot 2025 tidak tersedia; tidak bisa dipastikan"
        return "tidak cocok dengan snapshot 2025 (angka Gemini perlu dicek ulang)"

    out["selisih_2026_vs_gemini_pct"] = (out["snapshot_2026_dasar_tubes1"] - out["angka_gemini"]) / out["angka_gemini"] * 100
    out["kesimpulan"] = out.apply(verdict, axis=1)
    return out


# ---------------------------------------------------------------------------
# T1-06 Optimasi jangkauan unik
# ---------------------------------------------------------------------------
def greedy_max_coverage(long: pd.DataFrame, candidates: pd.DataFrame, k: int, year: int = END_YEAR) -> dict:
    """Greedy maximum coverage: tiap langkah memilih venue yang menambah penulis unik terbanyak.
    Pembanding (naive) = k kandidat teratas menurut jumlah paper (urutan T1-01).
    Seri dipecah menurut urutan kandidat agar hasil deterministik."""
    order = list(candidates["venue_key"])
    l = long[(long["year"] == year) & long["venue_key"].isin(order)]
    sets = {v: set(g["author_id"]) for v, g in l.groupby("venue_key")}

    covered: Set[str] = set()
    chosen, steps = [], []
    for _ in range(k):
        best = max((v for v in order if v not in chosen), key=lambda v: (len(sets.get(v, set()) - covered), -order.index(v)))
        gain = len(sets.get(best, set()) - covered)
        covered |= sets.get(best, set())
        chosen.append(best)
        steps.append({"step": len(chosen), "venue_key": best, "marginal_authors": gain, "cumulative_authors": len(covered)})

    naive = order[:k]
    naive_cov = len(set().union(*(sets.get(v, set()) for v in naive)))
    return {
        "k": k,
        "year": year,
        "greedy_venues": chosen,
        "greedy_unique_authors": len(covered),
        "naive_venues": naive,
        "naive_unique_authors": naive_cov,
        "gain_authors": len(covered) - naive_cov,
        "gain_pct": (len(covered) - naive_cov) / naive_cov * 100 if naive_cov else np.nan,
        "steps": pd.DataFrame(steps),
    }


def exhaustive_max_coverage(long: pd.DataFrame, candidates: pd.DataFrame, k: int,
                            year: int = END_YEAR, chunk: int = 2000) -> dict:
    """Memeriksa SEMUA kombinasi k kandidat dan mengembalikan jangkauan maksimum yang sebenarnya.
    Dipakai untuk membuktikan apakah hasil greedy optimal. Layak dihitung karena kandidat hanya 30
    (C(30,3) = 4.060 dan C(30,5) = 142.506 kombinasi).

    Cara hitung: setiap penulis diberi bitmask venue kandidat tempat ia publikasi pada `year`;
    penulis dengan bitmask sama dikelompokkan. Jangkauan sebuah kombinasi = jumlah penulis
    yang bitmask-nya beririsan dengan bitmask kombinasi."""
    order = list(candidates["venue_key"])
    pos = {v: i for i, v in enumerate(order)}
    l = long[(long["year"] == year) & long["venue_key"].isin(order)]
    bits = np.left_shift(np.int64(1), l["venue_key"].map(pos).to_numpy(dtype=np.int64))
    # `long` unik per (penulis, venue, tahun), jadi jumlah bit = OR bit
    author_mask = pd.Series(bits, index=l["author_id"].to_numpy()).groupby(level=0).sum()
    counts = author_mask.value_counts()
    masks, weights = counts.index.to_numpy(dtype=np.int64), counts.to_numpy(dtype=np.int64)

    best_cov, best_combo, n = -1, None, 0
    combos = combinations(range(len(order)), k)
    while True:
        block = list(itertools_islice(combos, chunk))
        if not block:
            break
        cm = np.array([sum(1 << i for i in c) for c in block], dtype=np.int64)
        cov = ((masks[None, :] & cm[:, None]) != 0).astype(np.int64) @ weights
        j = int(cov.argmax())
        if cov[j] > best_cov:
            best_cov, best_combo = int(cov[j]), block[j]
        n += len(block)
    return {"k": k, "year": year, "n_combinations": n,
            "best_venues": [order[i] for i in best_combo], "best_unique_authors": best_cov}
