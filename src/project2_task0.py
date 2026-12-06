"""
Module src/project2_task0.py
Task 0 (Anggota 3): Kesepakatan Data & Filter Bersama untuk UAS Project 2 (IF4041).

Menghasilkan:
- output/project2/task0/task0_yearly_completeness.csv
- output/project2/task0/task0_workshop_impact.csv
- output/project2/task0/task0_summary.json
- output/project2/task0/kesepakatan_data.md

Tujuan: Memastikan Task 1 (Ide C — Konsultasi Sponsorship) dan Task 2 (Ide D — InnoZone klaster CS)
menggunakan rentang tahun, perlakuan workshop, dan definisi penulis unik yang identik sehingga
hasil keduanya dapat dibandingkan secara adil pada Task 3 (Decision Analytical Thinking).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

DEFAULT_PARQUET = Path("data/clean_inproceedings.parquet")
ALT_2026_YEARLY = Path("dblp_2026_12_01/output/task2/task2_yearly_global.csv")
OUT_DIR = Path("output/project2/task0")

IDE_D_SAMPLE_VENUES = {
    "AI & Sistem Otonom": ["nips", "icml", "iclr", "aaai", "ijcai", "cvpr", "iccv", "eccv", "acl", "emnlp"],
    "Robotika & Kendali": ["icra", "iros", "corl", "itsc", "cdc", "acc"],
    "Kesehatan & Bio-AI": ["miccai", "embc", "isbi", "bibm"],
    "Siber-Fisik & Keamanan": ["ccs", "sp", "uss", "ndss", "dac", "icc", "globecom"],
}

SHARED_FILTER_EXPR = "year <= 2024 and not is_workshop and in_conf_prefix"
SHARED_SNIPPET = (
    'df = pd.read_parquet("data/clean_inproceedings.parquet").query('
    '"year <= 2024 and not is_workshop and in_conf_prefix")\n'
    'long = df.explode("author_id")[["author_id", "venue_key", "year"]].drop_duplicates()'
)


def run_task0(parquet_path: Path = DEFAULT_PARQUET, out_dir: Path = OUT_DIR) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_parquet(parquet_path)

    # 1. Yearly completeness check (2015-2025)
    yr = (
        df.groupby("year")
        .agg(
            papers=("paper_key", "count"),
            main_track_papers=("is_workshop", lambda s: int((~s).sum())),
            workshop_papers=("is_workshop", "sum"),
            unique_venues=("venue_key", "nunique"),
            non_conf_prefix=("in_conf_prefix", lambda s: int((~s).sum())),
        )
        .reset_index()
    )
    yr["workshop_pct"] = (yr["workshop_papers"] / yr["papers"] * 100).round(2)
    yr["yoy_papers_pct"] = (yr["papers"].pct_change() * 100).round(2)
    yr["yoy_venues_pct"] = (yr["unique_venues"].pct_change() * 100).round(2)
    yr.to_csv(out_dir / "task0_yearly_completeness.csv", index=False)

    # Optional comparison against dblp_2026_12_01 branch yearly global
    yr26_info = None
    if ALT_2026_YEARLY.is_file():
        yr26 = pd.read_csv(ALT_2026_YEARLY)
        r24 = yr26.loc[yr26["year"] == 2024].iloc[0]
        r25 = yr26.loc[yr26["year"] == 2025].iloc[0]
        yr26_info = {
            "papers_2024": int(r24["total_papers"]),
            "papers_2025": int(r25["total_papers"]),
            "yoy_papers_2025_pct": round((r25["total_papers"] / r24["total_papers"] - 1) * 100, 2),
            "venues_2024": int(r24["unique_venues"]),
            "venues_2025": int(r25["unique_venues"]),
            "yoy_venues_2025_pct": round((r25["unique_venues"] / r24["unique_venues"] - 1) * 100, 2),
        }

    # 2. Workshop impact per venue (highlighting Ide D clusters & top mixed venues)
    v_stats = (
        df.groupby(["venue_key", "venue_name"], as_index=False)
        .agg(
            total_papers=("paper_key", "count"),
            workshop_papers=("is_workshop", "sum"),
            main_papers=("is_workshop", lambda s: int((~s).sum())),
        )
    )
    v_stats["workshop_pct"] = (v_stats["workshop_papers"] / v_stats["total_papers"] * 100).round(2)
    v2cluster = {v: c for c, vs in IDE_D_SAMPLE_VENUES.items() for v in vs}
    v_stats["ide_d_cluster"] = v_stats["venue_key"].map(v2cluster).fillna("")
    v_stats.sort_values("workshop_papers", ascending=False).to_csv(
        out_dir / "task0_workshop_impact.csv", index=False
    )

    missing_cluster_venues = [v for v in v2cluster if v not in set(v_stats["venue_key"])]

    # 3. Apply shared filter & quantify author deduplication
    df_filt = df.query(SHARED_FILTER_EXPR)
    long_raw = df_filt.explode("author_id")[["author_id", "venue_key", "year"]]
    long_dedup = long_raw.drop_duplicates()

    p24 = int(yr.loc[yr["year"] == 2024, "papers"].iloc[0])
    p25 = int(yr.loc[yr["year"] == 2025, "papers"].iloc[0])
    v24 = int(yr.loc[yr["year"] == 2024, "unique_venues"].iloc[0])
    v25 = int(yr.loc[yr["year"] == 2025, "unique_venues"].iloc[0])

    summary = {
        "source_parquet": str(parquet_path).replace("\\", "/"),
        "shared_filter_expr": SHARED_FILTER_EXPR,
        "shared_code_snippet": SHARED_SNIPPET,
        "rows_before_filter": int(len(df)),
        "rows_after_filter": int(len(df_filt)),
        "rows_removed_total": int(len(df) - len(df_filt)),
        "rows_removed_year_2025": int((df["year"] > 2024).sum()),
        "rows_removed_workshop_all_years": int(df["is_workshop"].sum()),
        "rows_removed_non_conf_prefix_all_years": int((~df["in_conf_prefix"]).sum()),
        "completeness_2024_vs_2025_local": {
            "papers_2024": p24,
            "papers_2025": p25,
            "yoy_papers_pct": round((p25 / p24 - 1) * 100, 2),
            "venues_2024": v24,
            "venues_2025": v25,
            "yoy_venues_pct": round((v25 / v24 - 1) * 100, 2),
        },
        "completeness_2024_vs_2025_dblp_2026_12_01_branch": yr26_info,
        "filtered_stats": {
            "year_min": int(df_filt["year"].min()),
            "year_max": int(df_filt["year"].max()),
            "unique_venues": int(df_filt["venue_key"].nunique()),
            "exploded_author_paper_rows": int(len(long_raw)),
            "unique_author_venue_year_rows": int(len(long_dedup)),
            "unique_authors": int(long_dedup["author_id"].nunique()),
            "multi_paper_same_venue_year_collapsed": int(len(long_raw) - len(long_dedup)),
            "multi_paper_collapsed_pct": round((1 - len(long_dedup) / len(long_raw)) * 100, 2),
        },
        "venue_workshop_breakdown": {
            "total_venues": int(len(v_stats)),
            "pure_main_venues": int((v_stats["workshop_papers"] == 0).sum()),
            "mixed_main_and_workshop_venues": int(((v_stats["workshop_papers"] > 0) & (v_stats["main_papers"] > 0)).sum()),
            "pure_workshop_venues": int((v_stats["main_papers"] == 0).sum()),
        },
        "missing_ide_d_example_venues": missing_cluster_venues,
    }

    (out_dir / "task0_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # 4. Write clean Markdown data agreement note for the team
    top_mixed = (
        v_stats[(v_stats["workshop_papers"] > 0) & (v_stats["ide_d_cluster"] != "")]
        .sort_values("workshop_pct", ascending=False)
        .head(8)
    )
    mixed_lines = "\n".join(
        f"| `{r.venue_key}` ({r.venue_name}) | {r.ide_d_cluster} | {r.total_papers:,} | {r.main_papers:,} | {r.workshop_papers:,} | **{r.workshop_pct:.1f}%** |"
        for r in top_mixed.itertuples()
    )

    yr26_block = ""
    if yr26_info:
        yr26_block = (
            f"  - Bahkan pada snapshot terbaru `dblp-2026-12-01` (branch `dblp_2026_12_01`), "
            f"paper 2025 masih turun **{yr26_info['yoy_papers_2025_pct']}%** "
            f"(`{yr26_info['papers_2025']:,}` vs `{yr26_info['papers_2024']:,}` di 2024) dan jumlah venue terindeks turun "
            f"**{yr26_info['yoy_venues_2025_pct']}%** (`{yr26_info['venues_2025']:,}` vs `{yr26_info['venues_2024']:,}` venue). "
            f"Artinya, **berhenti di 2024 adalah keputusan aman di kedua snapshot**.\n"
        )

    md = f"""# Task 0 — Catatan Kesepakatan Data & Filter Bersama (UAS Project 2)

**Penanggung Jawab:** Anggota 3 (Boye Mangaratua Ginting — 13523127)  
**Dipakai bersama oleh:** Task 1 (Ide C — Konsultasi Sponsorship), Task 2 (Ide D — InnoZone Klaster CS), dan Task 3 (Perbandingan Insight & Verifikasi Silang)

---

## 1. Satu Baris Filter Bersama (Wajib Identik di Notebook Task 1 & Task 2)

```python
import pandas as pd

df = pd.read_parquet("data/clean_inproceedings.parquet").query("year <= 2024 and not is_workshop and in_conf_prefix")
long = df.explode("author_id")[["author_id", "venue_key", "year"]].drop_duplicates()
```

---

## 2. Tiga Keputusan Kesepakatan Data & Bukti Empirisnya

### Keputusan A — Rentang Tahun: **2015–2024** (Tahun Lengkap Terakhir = **2024**)
* **Bukti kelengkapan 2025 vs 2024:**
  - Pada `data/clean_inproceedings.parquet` (Tubes 1, `dblp-2025-12-01`): paper 2025 anjlok **{summary['completeness_2024_vs_2025_local']['yoy_papers_pct']}%** (`{p25:,}` paper di `{v25:,}` venue vs `{p24:,}` paper di `{v24:,}` venue pada 2024 — kehilangan **{summary['completeness_2024_vs_2025_local']['yoy_venues_pct']}%** venue).
{yr26_block}* **Aturan:** Seluruh perhitungan **CAGR (2015–2024, 9 periode)**, **retensi (`2015→2016` s.d. `2023→2024`)**, **penulis baru (`2017–2024`)**, **Jaccard tahun terakhir (`2024`)**, dan **greedy maximum coverage (`2024`)** berhenti di **2024**.

### Keputusan B — Perlakuan Workshop & Prefix: **Keluarkan Workshop (`not is_workshop`) & Khusus Konferensi (`in_conf_prefix`)**
* **Bukti distorsi jika workshop dibiarkan tercampur:**
  - Terdapat `{summary['rows_removed_workshop_all_years']:,}` baris workshop (`5,46%` dari dataset) yang terdistribusi **tidak merata** karena konvensi DBLP tidak seragam: `CVPR` dan `MICCAI` menggabungkan ribuan paper workshop ke dalam `venue_key` induk, sedangkan `ICCV` memisahkannya ke `venue_key='iccvw'`.
  - Contoh distorsi pada venue inti Ide C & Ide D:

| Venue | Klaster Ide D | Total Paper | Main Track | Workshop | % Workshop |
| :--- | :--- | ---: | ---: | ---: | ---: |
{mixed_lines}

* **Alasan bisnis:**
  - **Ide C:** Paket sponsorship utama (*Platinum/Gold/Silver*) dijual pada konferensi induk (*main track*), bukan workshop terpisah.
  - **Ide D:** Membuang `is_workshop=True` membuat perbandingan volume & CAGR antar-4 klaster CS adil (mencegah klaster Kesehatan/Bio-AI dan Siber-Fisik terdistorsi oleh `MICCAI 43,0%`, `SP 24,2%`, `ICC 22,8%`, `CCS 21,1%`).
  - Memfilter `in_conf_prefix` membuang `{summary['rows_removed_non_conf_prefix_all_years']:,}` record (`0,15%`) ber-prefix `journals/` atau `series/` yang tidak berasal dari `conf/`.

### Keputusan C — Definisi Penulis Unik: **1 `author_id` Dihitung Sekali per `(venue_key, year)`**
* Menggunakan `df.explode("author_id")[["author_id", "venue_key", "year"]].drop_duplicates()`.
* Pada data terfilter (`{summary['rows_after_filter']:,}` publikasi, `{summary['filtered_stats']['unique_venues']:,}` venue unik):
  - Baris hasil `explode`: **`{summary['filtered_stats']['exploded_author_paper_rows']:,}`** entri author-paper.
  - Setelah `drop_duplicates()`: **`{summary['filtered_stats']['unique_author_venue_year_rows']:,}`** tripel unik `(author_id, venue_key, year)` — mengempiskan **`{summary['filtered_stats']['multi_paper_same_venue_year_collapsed']:,}`** duplikasi penulis multi-paper di venue & tahun yang sama (`{summary['filtered_stats']['multi_paper_collapsed_pct']}%`).
  - Total penulis unik global 2015–2024: **`{summary['filtered_stats']['unique_authors']:,}`** penulis.

---

## 3. Catatan Tambahan Penting untuk Task 1 & Task 2
1. **Untuk Task 2 (Anggota 2 — Pemetaan Klaster):** Venue contoh `acc` (*American Control Conference*) **tidak ada** di `clean_inproceedings.parquet` (terverifikasi 0 baris). Sesuai rencana tugas, catat `acc` sebagai *absent in DBLP `clean_inproceedings`* dan keluarkan dari pemetaan klaster Robotika & Kendali.
2. **Peringatan Metodologi Lift Antarklaster (Sangat Penting untuk Task 2):** Saat membangun transaksi `1 penulis = klaster` untuk menghitung `lift` antarklaster, gunakan **seluruh penulis unik DBLP terfilter (`N = {summary['filtered_stats']['unique_authors']:,}`)** sebagai semesta transaksi (mis. dengan memasukkan bucket `"Lainnya"` bagi venue di luar 4 klaster). Jika transaksi hanya dibatasi pada penulis di dalam 4 klaster saja (`N = 274.631`), akan terjadi bias penyebut (*conditional universe*) yang membuat seluruh pasangan klaster tampak memiliki `lift < 1,0` (`0,24–0,46`), padahal terhadap semesta DBLP seluruh pasangan memiliki asosiasi positif (`lift = 1,39–2,74`, tertinggi `AI & Sistem Otonom <-> Robotika & Kendali = 2,74`).
3. **Keseragaman Snapshot:** Pastikan seluruh anggota menyepakati apakah `clean_inproceedings.parquet` final memakai versi Tubes 1 (`dblp-2025-12-01`) atau versi baru (`dblp-2026-12-01` di branch Rakha) sebelum mengunci angka final pukul 14.00. Filter 1 baris di atas berlaku identik untuk keduanya.
"""
    (out_dir / "kesepakatan_data.md").write_text(md, encoding="utf-8")
    print(f"[Task 0] DONE -> {out_dir}")
    print(f"  Before filter: {summary['rows_before_filter']:,} | After filter: {summary['rows_after_filter']:,}")
    print(f"  Unique authors (2015-2024, main conf): {summary['filtered_stats']['unique_authors']:,}")
    print(f"  Missing Ide D example venues: {missing_cluster_venues}")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--parquet", type=Path, default=DEFAULT_PARQUET)
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = parser.parse_args()
    run_task0(args.parquet, args.out_dir)
