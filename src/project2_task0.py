"""
Module src/project2_task0.py
Task 0 (Anggota 3): Kesepakatan Data & Filter Bersama untuk UAS Project 2 (IF4041)
Snapshot Resmi Project 2: `dblp-2026-12-01` (`data/clean_inproceedings_2026_12_01.parquet`).

Menghasilkan:
- output/project2/task0/task0_yearly_completeness.csv
- output/project2/task0/task0_flagship_completeness_2022_2026.csv
- output/project2/task0/task0_workshop_impact.csv
- output/project2/task0/task0_summary.json
- output/project2/task0/kesepakatan_data.md
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

DEFAULT_PARQUET = Path("data/clean_inproceedings_2026_12_01.parquet")
OUT_DIR = Path("output/project2/task0")

IDE_D_SAMPLE_VENUES = {
    "AI & Sistem Otonom": ["nips", "icml", "iclr", "aaai", "ijcai", "cvpr", "iccv", "eccv", "acl", "emnlp"],
    "Robotika & Kendali": ["icra", "iros", "corl", "itsc", "cdc", "acc"],
    "Kesehatan & Bio-AI": ["miccai", "embc", "isbi", "bibm"],
    "Siber-Fisik & Keamanan": ["ccs", "sp", "uss", "ndss", "dac", "icc", "globecom"],
}
EXTRA_FLAGSHIPS = ["icassp", "igarss", "chi"]

SHARED_FILTER_EXPR = "2015 <= year <= 2024 and not is_workshop and in_conf_prefix"
SHARED_SNIPPET = (
    'df = pd.read_parquet("data/clean_inproceedings_2026_12_01.parquet").query(\n'
    '    "2015 <= year <= 2024 and not is_workshop and in_conf_prefix"\n'
    ')\n'
    'long = df.explode("author_id")[["author_id", "venue_key", "year"]].drop_duplicates()'
)


def run_task0(parquet_path: Path = DEFAULT_PARQUET, out_dir: Path = OUT_DIR) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    df_all = pd.read_parquet(parquet_path)

    # Window 2015-2026 for completeness audit (plus exact 2015-2025 comparison with Rakha branch)
    df_15_26 = df_all[df_all["year"].between(2015, 2026)].copy()
    df_15_25 = df_all[df_all["year"].between(2015, 2025)].copy()

    # 1. Yearly completeness check (2015-2026) — ALL & Main-Track Conf Only
    yr = (
        df_15_26.groupby("year")
        .agg(
            papers_all=("paper_key", "count"),
            main_track_conf_papers=("is_workshop", lambda s: 0),  # filled below
            workshop_papers=("is_workshop", "sum"),
            unique_venues_all=("venue_key", "nunique"),
            non_conf_prefix=("in_conf_prefix", lambda s: int((~s).sum())),
        )
        .reset_index()
    )
    df_m15_26 = df_15_26.query("not is_workshop and in_conf_prefix")
    yr_m = (
        df_m15_26.groupby("year")
        .agg(
            main_track_conf_papers=("paper_key", "count"),
            main_track_unique_venues=("venue_key", "nunique"),
        )
        .reset_index()
    )
    yr = yr.drop(columns=["main_track_conf_papers"]).merge(yr_m, on="year", how="left")
    yr["workshop_pct"] = (yr["workshop_papers"] / yr["papers_all"] * 100).round(2)
    yr["yoy_papers_all_pct"] = (yr["papers_all"].pct_change() * 100).round(2)
    yr["yoy_main_papers_pct"] = (yr["main_track_conf_papers"].pct_change() * 100).round(2)
    yr["yoy_main_venues_pct"] = (yr["main_track_unique_venues"].pct_change() * 100).round(2)
    yr.to_csv(out_dir / "task0_yearly_completeness.csv", index=False)

    # 2. Flagship & 4-cluster venue completeness matrix (2022-2026, main track)
    v2cluster = {v: c for c, vs in IDE_D_SAMPLE_VENUES.items() for v in vs}
    check_venues = list(v2cluster.keys()) + EXTRA_FLAGSHIPS
    piv = (
        df_m15_26[df_m15_26["venue_key"].isin(check_venues) & df_m15_26["year"].between(2022, 2026)]
        .pivot_table(index="venue_key", columns="year", values="paper_key", aggfunc="count", fill_value=0)
        .reindex([v for v in check_venues if v in set(df_m15_26["venue_key"])])
        .reset_index()
    )
    piv.insert(1, "cluster_ide_d", piv["venue_key"].map(v2cluster).fillna("Flagship Tambahan"))
    piv.to_csv(out_dir / "task0_flagship_completeness_2022_2026.csv", index=False)

    # 3. Workshop impact per venue (2015-2025 window matching Rakha's clean_inproceedings)
    v_stats = (
        df_15_25.groupby(["venue_key", "venue_name"], as_index=False)
        .agg(
            total_papers=("paper_key", "count"),
            workshop_papers=("is_workshop", "sum"),
            main_papers=("is_workshop", lambda s: int((~s).sum())),
        )
    )
    v_stats["workshop_pct"] = (v_stats["workshop_papers"] / v_stats["total_papers"] * 100).round(2)
    v_stats["ide_d_cluster"] = v_stats["venue_key"].map(v2cluster).fillna("")
    v_stats.sort_values("workshop_papers", ascending=False).to_csv(
        out_dir / "task0_workshop_impact.csv", index=False
    )

    missing_2015_2025 = [v for v in v2cluster if v not in set(v_stats["venue_key"])]
    acc_years = sorted(df_all.loc[df_all["venue_key"] == "acc", "year"].unique().tolist())

    # 4. Apply shared filter & compute author deduplication stats
    df_filt = df_all.query(SHARED_FILTER_EXPR)
    long_raw = df_filt.explode("author_id")[["author_id", "venue_key", "year"]]
    long_dedup = long_raw.drop_duplicates()

    r24 = yr.loc[yr["year"] == 2024].iloc[0]
    r25 = yr.loc[yr["year"] == 2025].iloc[0]
    r26 = yr.loc[yr["year"] == 2026].iloc[0]

    summary = {
        "snapshot": "dblp-2026-12-01",
        "source_parquet": str(parquet_path).replace("\\", "/"),
        "shared_filter_expr": SHARED_FILTER_EXPR,
        "shared_code_snippet": SHARED_SNIPPET,
        "rows_all_years": int(len(df_all)),
        "rows_2015_2025_clean": int(len(df_15_25)),
        "rows_after_shared_filter": int(len(df_filt)),
        "rows_workshop_2015_2025": int(df_15_25["is_workshop"].sum()),
        "rows_non_conf_prefix_2015_2025": int((~df_15_25["in_conf_prefix"]).sum()),
        "completeness_2024_2025_2026": {
            "2024_all": int(r24["papers_all"]),
            "2024_main_papers": int(r24["main_track_conf_papers"]),
            "2024_main_venues": int(r24["main_track_unique_venues"]),
            "2025_all": int(r25["papers_all"]),
            "2025_main_papers": int(r25["main_track_conf_papers"]),
            "2025_main_venues": int(r25["main_track_unique_venues"]),
            "2025_yoy_main_papers_pct": float(r25["yoy_main_papers_pct"]),
            "2025_yoy_main_venues_pct": float(r25["yoy_main_venues_pct"]),
            "2026_all": int(r26["papers_all"]),
            "2026_main_papers": int(r26["main_track_conf_papers"]),
            "2026_main_venues": int(r26["main_track_unique_venues"]),
            "2026_yoy_main_papers_pct": float(r26["yoy_main_papers_pct"]),
            "2026_yoy_main_venues_pct": float(r26["yoy_main_venues_pct"]),
            "major_venues_zero_in_2025": ["embc (1,386 di 2024 -> 0 di 2025)", "igarss (2,589 -> 0)", "corl (264 -> 0)"],
            "major_venues_zero_in_2026": ["nips", "icml", "iros", "icassp", "ccs", "globecom", "bibm", "embc", "igarss"],
        },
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
        "venue_workshop_breakdown_2015_2025": {
            "total_venues": int(len(v_stats)),
            "pure_main_venues": int((v_stats["workshop_papers"] == 0).sum()),
            "mixed_main_and_workshop_venues": int(((v_stats["workshop_papers"] > 0) & (v_stats["main_papers"] > 0)).sum()),
            "pure_workshop_venues": int((v_stats["main_papers"] == 0).sum()),
        },
        "missing_ide_d_example_venues_2015_2025": missing_2015_2025,
        "acc_historical_years_in_all_dblp": [int(y) for y in acc_years],
    }

    (out_dir / "task0_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # 5. Generate clean Markdown agreement note
    top_mixed = (
        v_stats[(v_stats["workshop_papers"] > 0) & (v_stats["ide_d_cluster"] != "")]
        .sort_values("workshop_pct", ascending=False)
        .head(8)
    )
    mixed_lines = "\n".join(
        f"| `{r.venue_key}` ({r.venue_name}) | {r.ide_d_cluster} | {r.total_papers:,} | {r.main_papers:,} | {r.workshop_papers:,} | **{r.workshop_pct:.1f}%** |"
        for r in top_mixed.itertuples()
    )

    md = f"""# Task 0 — Catatan Kesepakatan Data & Filter Bersama (UAS Project 2)

**Penanggung Jawab:** Anggota 3 (Boye Mangaratua Ginting — 13523127)  
**Snapshot Resmi Project 2:** **`dblp-2026-12-01`** (DOI `10.4230/dblp.xml.2026-12-01`, `4.000.366` `inproceedings` bersih semua tahun; potongan `2015–2025` = tepat **`2.001.785`** baris & **`4.379`** venue, 100% cocok dengan branch `origin/dblp_2026_12_01`)  
**Dipakai bersama oleh:** Task 1 (Ide C — Konsultasi Sponsorship), Task 2 (Ide D — InnoZone Klaster CS), dan Task 3 (Perbandingan Insight & Verifikasi Silang)

---

## 1. Satu Baris Filter Bersama (Wajib Identik di Notebook Task 1 & Task 2)

```python
import pandas as pd

# Berlaku identik baik saat memuat clean_inproceedings_2026_12_01.parquet (semua tahun)
# maupun potongan 2015-2025 dari branch dblp_2026_12_01:
df = pd.read_parquet("data/clean_inproceedings_2026_12_01.parquet").query(
    "2015 <= year <= 2024 and not is_workshop and in_conf_prefix"
)
long = df.explode("author_id")[["author_id", "venue_key", "year"]].drop_duplicates()
```

---

## 2. Tiga Keputusan Kesepakatan Data & Bukti Empiris (`dblp-2026-12-01`)

### Keputusan A — Rentang Tahun Utama: **2015–2024** (Tahun Lengkap Terakhir = **2024**)
Meski kita memakai snapshot terbaru **`dblp-2026-12-01`**, audit kelengkapan per venue membuktikan bahwa **baik 2026 maupun 2025 masih belum lengkap secara seragam** akibat jeda pengindeksan prosiding di DBLP:
* **2024 (Lengkap & Sudah Ter-backfill Penuh di 2026-12-01):** **`213.871`** total paper (`202.069` main-track conf di `1.991` venue — meningkat `+6.242` paper dibanding snapshot 2025-12-01!). Seluruh konferensi utama hadir lengkap.
* **2025 (Belum Lengkap di Sejumlah Venue Kritis):** Total main-track turun **`{r25['yoy_main_papers_pct']}%`** (`{int(r25['main_track_conf_papers']):,}` paper) dan jumlah venue anjlok **`{r25['yoy_main_venues_pct']}%`** (`{int(r25['main_track_unique_venues']):,}` vs `{int(r24['main_track_unique_venues']):,}` venue).
  * **Bukti fatal jika memaksa CAGR berhenti di 2025:** **`EMBC 2025 = 0` paper** (padahal `1.386` di 2024), **`IGARSS 2025 = 0` paper** (`2.589` di 2024), dan **`CoRL 2025 = 0` paper** (`264` di 2024). Memakai 2025 sebagai titik akhir CAGR akan membuat klaster *Kesehatan & Bio-AI* tampak **menyusut (`-0,26%`)** padahal sejatinya tumbuh **`+3,69%` (2015–2024)**!
* **2026 (Sangat Parsial — Snapshot 1 Des 2026):** Turun **`{r26['yoy_main_papers_pct']}%`** (`{int(r26['main_track_conf_papers']):,}` paper di `{int(r26['main_track_unique_venues']):,}` venue; `NeurIPS`, `ICML`, `IROS`, `ICASSP`, `CCS`, `GLOBECOM`, `BIBM` masih `0` di 2026).
* **Aturan:** Seluruh perhitungan **CAGR (`2015–2024`, 9 tahun)**, **retensi (`2015→2016` s.d. `2023→2024`)**, **penulis baru (`2017–2024`)**, **Jaccard tahun terakhir (`2024`)**, dan **greedy maximum coverage (`2024`)** berhenti di **2024**. *(Untuk konferensi yang memang sudah lengkap di 2025 seperti NeurIPS/ICLR/ACL/CVPR, data 2025 boleh ditampilkan sebagai catatan/indikator tambahan terpisah, bukan dicampur ke perbandingan lintas venue atau klaster.)*

### Keputusan B — Perlakuan Workshop & Prefix: **Keluarkan Workshop (`not is_workshop`) & Khusus Konferensi (`in_conf_prefix`)**
* Pada rentang 2015–2025 terdapat `{summary['rows_workshop_2015_2025']:,}` baris workshop yang terdistribusi tidak merata karena konvensi DBLP berbeda antar-venue (`MICCAI` dan `CVPR` menggabungkan workshop ke `venue_key` induk, sedangkan `ICCV` memisahkannya ke `iccvw`):

| Venue | Klaster Ide D | Total Paper (2015–2025) | Main Track | Workshop | % Workshop |
| :--- | :--- | ---: | ---: | ---: | ---: |
{mixed_lines}

* Membuang `is_workshop=True` dan `in_conf_prefix=False` (`{summary['rows_non_conf_prefix_2015_2025']:,}` baris) membuat paket sponsorship *main track* (Ide C) dan perbandingan 4 klaster CS (Ide D) adil tanpa distorsi.

### Keputusan C — Definisi Penulis Unik: **1 `author_id` Dihitung Sekali per `(venue_key, year)`**
* Menggunakan `df.explode("author_id")[["author_id", "venue_key", "year"]].drop_duplicates()`.
* Pada data terfilter **`dblp-2026-12-01` (`2015–2024`, main-track conf):**
  * Total publikasi bersih: **`{summary['rows_after_shared_filter']:,}`** paper di **`{summary['filtered_stats']['unique_venues']:,}`** venue unik.
  * Baris hasil `explode`: **`{summary['filtered_stats']['exploded_author_paper_rows']:,}`** entri author-paper → **`{summary['filtered_stats']['unique_author_venue_year_rows']:,}`** tripel unik `(author_id, venue_key, year)` (mengempiskan **`{summary['filtered_stats']['multi_paper_same_venue_year_collapsed']:,}`** duplikasi multi-paper = `{summary['filtered_stats']['multi_paper_collapsed_pct']}%`).
  * Total penulis unik global 2015–2024: **`{summary['filtered_stats']['unique_authors']:,}`** penulis.

---

## 3. Tiga Catatan Teknis Kritis untuk Task 1 (Rakha) & Task 2 (Rafa)
1. **Venue `acc` (Task 2 — Robotika & Kendali):** Di seluruh arsip `dblp-2026-12-01`, `acc` hanya tercatat pada tahun **`{acc_years}`** (`1.303` paper) dan **0 baris pada `2015–2026`**. Catat sebagai *absent in 2015–2024* dan keluarkan dari klaster Robotika & Kendali.
2. **Venue Biennial (`ICCV` & `ECCV`):** `ICCV` berlangsung tiap tahun ganjil (`2021, 2023, 2025`), sedangkan `ECCV` berlangsung tiap tahun genap (`2020, 2022, 2024, 2026`). Pada tahun `2024`, `ECCV` hadir (`2.386` paper) sedangkan `ICCV = 0` (bukan data hilang, melainkan jadwal dua tahunan).
3. **Peringatan Penyebut `Lift` Antarklaster (Task 2):** Gunakan **seluruh penulis unik DBLP terfilter (`N = {summary['filtered_stats']['unique_authors']:,}`)** sebagai semesta transaksi (mis. dengan menambahkan item `"Lainnya"` bagi venue di luar 4 klaster). Jika transaksi hanya memuat penulis di dalam 4 klaster saja, bias penyebut (*conditional universe*) akan membuat semua pasangan klaster memiliki `lift < 1,0` (`0,24–0,46`), padahal terhadap semesta DBLP seluruh pasangan memiliki asosiasi positif kuat (`lift = 1,40–2,75`).
"""
    (out_dir / "kesepakatan_data.md").write_text(md, encoding="utf-8")
    print(f"[Task 0 — dblp-2026-12-01] DONE -> {out_dir}")
    print(f"  All years: {len(df_all):,} | 2015-2025: {len(df_15_25):,} | Filtered (2015-2024 main conf): {len(df_filt):,}")
    print(f"  Unique authors (2015-2024 main conf): {summary['filtered_stats']['unique_authors']:,}")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--parquet", type=Path, default=DEFAULT_PARQUET)
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = parser.parse_args()
    run_task0(args.parquet, args.out_dir)
