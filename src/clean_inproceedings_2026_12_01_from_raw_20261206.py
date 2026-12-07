"""
Module src/clean_inproceedings_2026_12_01_from_raw_20261206.py

Builds a clean inproceedings parquet for the dblp-2026-12-01 snapshot from the RAW parquet
extracted on 2026-12-06 (2015-2025 only):

    data/raw_inproceedings_snapshot-dblp-2026-12-01_extracted-20261206.parquet

The preprocessing follows `src/build_clean_inproceedings_2026.py` (branch
project2/task0-task3-anggota3) step by step. That script parses the XML.gz and cleans the
result inside one function, so it cannot take a parquet as input. This module replaces only
its parsing step:

    XML parsing (build_clean_2026)            ->  read raw parquet + apply T03 to `authors`
    T01, T02, T04, T05 + final schema         ->  copied line for line, helpers imported

Differences from Task 0's all-years file, by design of the input:
- Input covers 2015-2025 only, so the output covers 2015-2025 only.
- T04 picks `venue_name` as the most frequent booktitle across the years it sees. With
  2015-2025 only, a few venues may get a different display name. Row counts, `is_workshop`,
  `in_conf_prefix`, `year` and T05 are unaffected (computed per row or per venue-year).

Expected result (from data/clean_inproceedings_2026_12_01_summary.json, Task 0 branch):
- 2,001,785 rows for 2015-2025
- shared filter "2015 <= year <= 2024 and not is_workshop and in_conf_prefix":
  1,699,808 rows, 1,637,505 unique authors (Task 3 inputs_task1_task2.json)
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd

# Helpers come from Anggota 3's script so the rules stay identical.
# Note: that module imports lxml at the top, so lxml must be installed.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_clean_inproceedings_2026 import (  # noqa: E402
    GENERIC_TITLES,
    WS_RE,
    clean_display_candidate,
    file_sha256,
    norm_str,
    normalize_title_key,
)

SNAPSHOT = "dblp-2026-12-01"
RAW_COLUMNS = ["paper_key", "authors", "title", "year_raw", "booktitle", "crossref", "key_prefix", "venue_key"]

EXPECTED = {
    "rows_2015_2025": 2_001_785,
    "papers_by_year": {
        2015: 161_320, 2016: 162_127, 2017: 168_117, 2018: 176_581, 2019: 188_765,
        2020: 172_032, 2021: 178_476, 2022: 178_341, 2023: 201_741, 2024: 213_871, 2025: 200_414,
    },
    "filtered_rows": 1_699_808,
    "filtered_unique_authors": 1_637_505,
}
SHARED_FILTER = "2015 <= year <= 2024 and not is_workshop and in_conf_prefix"


def t03_authors(authors) -> list:
    """T03 exactly as done during XML parsing in build_clean_2026:
    norm_str each name (NFC + whitespace), drop empty, drop duplicates within the paper, keep order."""
    out, seen_a = [], set()
    for a in (authors if authors is not None else []):
        a_txt = norm_str(a)
        if a_txt and a_txt not in seen_a:
            seen_a.add(a_txt)
            out.append(a_txt)
    return out


def clean_from_raw(raw_parquet: Path, out_parquet: Path, summary_json: Path) -> dict:
    raw_parquet = raw_parquet.resolve()
    out_parquet = out_parquet.resolve()
    summary_json = summary_json.resolve()
    out_parquet.parent.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    print(f"[Step 1] Reading raw inproceedings from {raw_parquet} ...", flush=True)
    df = pd.read_parquet(raw_parquet, columns=RAW_COLUMNS)

    # Replaces the XML parsing step: same column names as build_clean_2026 + T03 on authors.
    df = df.rename(columns={"authors": "author_id"})
    df["author_id"] = df["author_id"].map(t03_authors)
    print(f"[Step 1] Loaded {len(df):,} raw inproceedings in {time.time()-t0:.1f}s", flush=True)

    # ---- From here: copied from build_clean_inproceedings_2026.py (T01-T05 + final schema) ----
    funnel = []
    def log_step(step: str, before: int, after: int, note: str = ""):
        funnel.append({"step": step, "rows_before": before, "rows_after": after, "removed": before - after, "note": note})
        print(f"  {step}: {before:,} -> {after:,} (-{before-after:,}) {note}", flush=True)

    n_raw = len(df)
    log_step(f"Raw extract: inproceedings 2015-2025 ({SNAPSHOT}, raw parquet extracted 2026-12-06)", n_raw, n_raw)

    # T01: Drop rows missing author, booktitle, venue_key, or valid 4-digit year
    n0 = len(df)
    bad = (
        df["author_id"].map(len).eq(0)
        | df["booktitle"].fillna("").str.strip().eq("")
        | df["venue_key"].fillna("").str.strip().eq("")
        | ~df["year_raw"].fillna("").str.fullmatch(r"\d{4}")
    )
    df = df.loc[~bad].copy()
    log_step("T01 Drop missing author/booktitle/venue_key/year", n0, len(df))

    # T02: Cast year to int16
    df["year"] = df["year_raw"].astype("int16")
    df["n_authors"] = df["author_id"].map(len).astype("int16")

    # T04: Venue normalization (identical to Notebook-dblp_2025_12_01.ipynb)
    n0 = len(df)
    df["venue_key"] = df["venue_key"].map({v: norm_str(v) for v in df["venue_key"].unique()})
    bt_clean = df["booktitle"].map({b: norm_str(b) for b in df["booktitle"].unique()})
    df["in_conf_prefix"] = df["key_prefix"].eq("conf")
    df["is_workshop"] = bt_clean.map({b: bool(WS_RE.search(b)) for b in bt_clean.unique()})

    cand_bt = bt_clean.map({b: clean_display_candidate(b) for b in bt_clean.unique()})
    has_main = df.groupby("venue_key")["is_workshop"].transform(lambda s: (~s).any())
    use_for_name = (~df["is_workshop"]) | (~has_main)
    name_counts = (
        pd.DataFrame({"venue_key": df.loc[use_for_name, "venue_key"], "cand": cand_bt[use_for_name]})
        .value_counts()
        .reset_index(name="n")
    )
    name_counts["len"] = name_counts["cand"].str.len()
    name_counts = name_counts.sort_values(["venue_key", "n", "len", "cand"], ascending=[True, False, True, True])
    venue_name_map = name_counts.drop_duplicates("venue_key").set_index("venue_key")["cand"].to_dict()
    df["venue_name"] = df["venue_key"].map(venue_name_map)
    log_step("T04 Venue normalization", n0, len(df), f"unique venues={df['venue_key'].nunique():,}")

    # T05: Tier-1 + Tier-2 duplicates
    n0 = len(df)
    assert df["paper_key"].is_unique, "Duplicate paper_key found!"
    norm_title = normalize_title_key(df["title"])
    matchable = norm_title.str.len().ge(8) & ~norm_title.isin(GENERIC_TITLES)
    cand_mask = matchable & pd.DataFrame({
        "venue_key": df["venue_key"],
        "year": df["year"],
        "norm_title": norm_title,
    }).duplicated(keep=False)
    cand = (
        df.loc[cand_mask, ["paper_key", "venue_key", "year", "author_id"]]
        .assign(
            _norm_title=norm_title[cand_mask],
            _author_set=df.loc[cand_mask, "author_id"].map(frozenset),
        )
        .sort_values("paper_key", ascending=True)
    )
    kept_series = cand.groupby(["venue_key", "year", "_norm_title", "_author_set"])["paper_key"].transform("first")
    dup_idx = cand[cand["paper_key"] != kept_series].index
    df = df.drop(index=dup_idx).copy()
    log_step("T05 Remove Tier-2 duplicates", n0, len(df))

    # Final schema matching clean_inproceedings.parquet
    cols = [
        "paper_key", "author_id", "n_authors", "title", "year",
        "booktitle", "crossref", "key_prefix", "venue_key", "venue_name",
        "in_conf_prefix", "is_workshop",
    ]
    df = df[cols].reset_index(drop=True)
    tmp_p = out_parquet.with_name(out_parquet.name + ".tmp")
    df.to_parquet(tmp_p, index=False, compression="zstd")
    tmp_p.replace(out_parquet)
    # ---- End of copied block ----

    papers_by_year = {int(k): int(v) for k, v in df["year"].value_counts().sort_index().items()}
    summary = {
        "snapshot": SNAPSHOT,
        "source_raw_parquet": str(raw_parquet.name),
        "preprocessing_source": "src/build_clean_inproceedings_2026.py (branch project2/task0-task3-anggota3)",
        "parquet_file": str(out_parquet.name),
        "size_bytes": out_parquet.stat().st_size,
        "sha256": file_sha256(out_parquet),
        "rows": int(len(df)),
        "year_min": int(df["year"].min()),
        "year_max": int(df["year"].max()),
        "unique_venues": int(df["venue_key"].nunique()),
        "papers_by_year": papers_by_year,
        "funnel": funnel,
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    summary_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[DONE] Saved {out_parquet} ({summary['size_bytes']/1024/1024:.2f} MB) in {summary['elapsed_seconds']}s")
    print(f"  {summary['year_min']}-{summary['year_max']}: {len(df):,} rows (Task 0 ref 2015-2025: {EXPECTED['rows_2015_2025']:,})")
    return summary


def verify_against_task0(clean_parquet: Path) -> pd.DataFrame:
    """Compares the clean file with Task 0's reference numbers. Returns a table of checks."""
    df = pd.read_parquet(clean_parquet, columns=["author_id", "year", "venue_key", "is_workshop", "in_conf_prefix"])
    checks = []
    by_year = df["year"].value_counts()
    for y, ref in EXPECTED["papers_by_year"].items():
        got = int(by_year.get(y, 0))
        checks.append({"check": f"papers {y}", "expected": ref, "actual": got})
    checks.append({"check": "rows 2015-2025", "expected": EXPECTED["rows_2015_2025"], "actual": int(len(df))})
    f = df.query(SHARED_FILTER)
    checks.append({"check": "shared filter: rows", "expected": EXPECTED["filtered_rows"], "actual": int(len(f))})
    n_auth = int(f["author_id"].explode().nunique())
    checks.append({"check": "shared filter: unique authors", "expected": EXPECTED["filtered_unique_authors"], "actual": n_auth})
    out = pd.DataFrame(checks)
    out["match"] = out["expected"].eq(out["actual"])
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", type=Path,
                        default=Path("data/raw_inproceedings_snapshot-dblp-2026-12-01_extracted-20261206.parquet"))
    parser.add_argument("--out", type=Path,
                        default=Path("data/clean_inproceedings_2026_12_01_from_raw_20261206.parquet"))
    parser.add_argument("--summary", type=Path,
                        default=Path("data/clean_inproceedings_2026_12_01_from_raw_20261206_summary.json"))
    args = parser.parse_args()
    clean_from_raw(args.raw, args.out, args.summary)
    print(verify_against_task0(args.out).to_string(index=False))
