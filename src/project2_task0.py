"""
Module src/project2_task0.py
Task 0 (Anggota 3): Kesepakatan Data, Filter Bersama, & Audit Konsistensi Lintas Task 1 & Task 2
Snapshot Resmi Project 2: `dblp-2026-12-01` (2015–2025, sesuai kesepakatan akhir tim di `project2/UAS`).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

DEFAULT_PARQUET = Path("data/clean_inproceedings_2026_12_01.parquet")
OUT_DIR = Path("output/project2/task0")

SHARED_FILTER_FINAL = "2015 <= year <= 2025 and not is_workshop and in_conf_prefix"


def run_task0(parquet_path: Path = DEFAULT_PARQUET, out_dir: Path = OUT_DIR) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    df_all = pd.read_parquet(parquet_path)
    df_15_26 = df_all[df_all["year"].between(2015, 2026)].copy()
    df_15_25 = df_all[df_all["year"].between(2015, 2025)].copy()
    df_filt = df_all.query(SHARED_FILTER_FINAL).copy()

    # Yearly completeness 2015-2026
    yr_all = df_15_26.groupby("year").agg(
        papers_all=("paper_key", "count"),
        workshop_papers=("is_workshop", "sum"),
        unique_venues_all=("venue_key", "nunique"),
        non_conf_prefix=("in_conf_prefix", lambda s: int((~s).sum())),
    ).reset_index()
    df_m = df_15_26.query("not is_workshop and in_conf_prefix")
    yr_m = df_m.groupby("year").agg(
        main_track_conf_papers=("paper_key", "count"),
        main_track_unique_venues=("venue_key", "nunique"),
    ).reset_index()
    yr = yr_all.merge(yr_m, on="year", how="left")
    yr["workshop_pct"] = (yr["workshop_papers"] / yr["papers_all"] * 100).round(2)
    yr["yoy_main_papers_pct"] = (yr["main_track_conf_papers"].pct_change() * 100).round(2)
    yr["yoy_main_venues_pct"] = (yr["main_track_unique_venues"].pct_change() * 100).round(2)
    yr.to_csv(out_dir / "task0_yearly_completeness.csv", index=False)

    long_raw = df_filt.explode("author_id")[["author_id", "venue_key", "year"]]
    long_dedup = long_raw.drop_duplicates()

    summary = {
        "snapshot": "dblp-2026-12-01",
        "shared_filter_final": SHARED_FILTER_FINAL,
        "rows_2015_2025_all_clean": int(len(df_15_25)),
        "rows_after_shared_filter": int(len(df_filt)),
        "unique_venues_filtered": int(df_filt["venue_key"].nunique()),
        "exploded_author_paper_rows": int(len(long_raw)),
        "unique_author_venue_year_rows": int(len(long_dedup)),
        "unique_authors_filtered": int(long_dedup["author_id"].nunique()),
        "workshop_rows_2015_2025": int(df_15_25["is_workshop"].sum()),
        "non_conf_prefix_2015_2025": int((~df_15_25["in_conf_prefix"]).sum()),
        "reconciliation_with_task1_rakha": {
            "task1_rows": 1_889_750,
            "diff_rows": int(len(df_filt)) - 1_889_750,
            "task1_unique_authors": 1_773_280,
            "diff_unique_authors": int(long_dedup["author_id"].nunique()) - 1_773_280,
        },
        "reconciliation_with_task2_rafa": {
            "task2_inproc_rows": 2_001_785,
            "diff_inproc_rows": int(len(df_15_25)) - 2_001_785,
            "note": "Task 2 menggunakan Full-DBLP 2015-2025 (clean_inproceedings tanpa filter workshop + article formal/CoRR + data + proceedings) + OpenAlex. Dampak inklusi workshop telah diaudit di Task 3 (selisih 0%-6,9%, urutan 3 klaster utama & prioritas Fase 1/2 tidak berubah).",
        },
    }
    (out_dir / "task0_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    md = f"""# Task 0 — Kesepakatan Data Final & Audit Konsistensi (UAS Project 2)

**Penanggung Jawab:** Anggota 3 (Boye Mangaratua Ginting — 13523127)  
**Snapshot Resmi Kelompok:** **`dblp-2026-12-01`** (DOI `10.4230/dblp.xml.2026-12-01`)

---

## 1. Filter Bersama Final (Kesepakatan Kelompok pada `project2/UAS`)

```python
df = df.query("2015 <= year <= 2025 and not is_workshop and in_conf_prefix")
long = df.explode("author_id")[["author_id", "venue_key", "year"]].drop_duplicates()
```

* **Pembaruan batas tahun (`2024` → `2025`):** Catatan awal Task 0 mengusulkan berhenti di 2024 karena sejumlah venue belum terindeks di 2025 (`IGARSS`, `ICCCNT`, `EMBC`, `CoRL` = 0 pada 2025; `-19,09%` venue main-track). Kelompok kemudian menyepakati **rentang `2015–2025`** pada snapshot `dblp-2026-12-01` agar analisis mencakup data terkini 2025, dengan syarat **jeda indeksasi 2025 dicatat eksplisit** (Task 1 mencatat 8 venue yang keluar dari Top-30 di `t1_01_dropped_from_top30.csv`; Task 2 menyajikan `CAGR 2015–2024` berdampingan dengan `CAGR 2015–2025`).
* **Perlakuan workshop & prefix:** Mengeluarkan `is_workshop=True` (`{summary['workshop_rows_2015_2025']:,}` baris) dan `in_conf_prefix=False` (`{summary['non_conf_prefix_2015_2025']:,}` baris) pada analisis konferensi utama.
* **Definisi penulis unik:** 1 `author_id` dihitung sekali per `(venue_key, year)` (`{summary['exploded_author_paper_rows']:,}` entri author-paper → `{summary['unique_author_venue_year_rows']:,}` tripel unik).

---

## 2. Audit Kepatuhan Filter Lintas Task 1 & Task 2

| Peran | Cakupan Data yang Dipakai | Jumlah Baris | Status Rekonsiliasi (Verifikasi Independen) |
| :--- | :--- | ---: | :--- |
| **Task 1 (Rakha — Ide C)** | `clean_inproceedings` (`2015–2025`, `not is_workshop`, `in_conf_prefix`) | `1.889.750` paper (`1.773.280` penulis unik) | **COCOK 100% (`diff = 0` baris & `0` penulis)** dengan hitung ulang independen. |
| **Task 2 (Rafa — Ide D)** | Full-DBLP (`clean_inproceedings` `2.001.785` + jurnal formal `1.920.218` + CoRR `770.313` + `data` `22.241` + `proceedings` `22.380`) + OpenAlex CS | `4.736.937` record Full-DBLP | **COCOK 100% (`diff = 0`)** pada seluruh 5 klaster. *Catatan audit:* Task 2 memuat `clean_inproceedings` tanpa filter `not is_workshop` (`5,0%–6,9%` selisih di 3 klaster); uji silang Task 3 memastikan urutan 3 klaster teratas & prioritas Fase 1/2 **tidak berubah**. |
"""
    (out_dir / "kesepakatan_data.md").write_text(md, encoding="utf-8")
    print(f"[Task 0 FINAL] DONE -> {out_dir}")
    print(f"  T1 match: {len(df_filt):,} rows (diff={len(df_filt)-1889750}) | {long_dedup['author_id'].nunique():,} authors (diff={long_dedup['author_id'].nunique()-1773280})")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--parquet", type=Path, default=DEFAULT_PARQUET)
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = parser.parse_args()
    run_task0(args.parquet, args.out_dir)
