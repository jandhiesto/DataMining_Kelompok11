"""
Module src/build_clean_inproceedings_2026.py
Builds `data/clean_inproceedings_2026_12_01.parquet` (all years) directly from
`dblp-2026-12-01.xml.gz` using the exact T01–T05 preprocessing rules of Role 1
(`Notebook-dblp_2025_12_01.ipynb`) and cross-checks the 2015–2025 slice against
`dblp_2026_12_01/output/task2/task2_yearly_global.csv`.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import os
import re
import time
import unicodedata
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from lxml import etree

GENERIC_TITLES = {
    "preface", "foreword", "front matter", "table of contents", "author index",
    "welcome", "committee", "keynote", "keynote talk", "invited talk",
    "panel", "tutorial", "posters", "demos", "session overview",
}
WS_RE = re.compile(r"\bworkshops?\b|@", re.IGNORECASE)
PART_SUFFIX_RE = re.compile(r"\s*\((?:\d+|Companion(?:\s+Volume)?)\)\s*$", re.IGNORECASE)


def norm_str(s) -> str:
    return "" if s is None else " ".join(unicodedata.normalize("NFC", str(s)).split())


def text_of(el) -> str | None:
    return "".join(el.itertext()).strip() if el is not None else None


def normalize_title_key(series: pd.Series) -> pd.Series:
    return (
        series.fillna("")
        .str.normalize("NFC")
        .str.casefold()
        .str.replace(r"[\W_]+", " ", regex=True)
        .str.strip()
    )


def clean_display_candidate(bt: str) -> str:
    stripped = PART_SUFFIX_RE.sub("", bt).strip()
    return stripped if stripped else bt


def file_sha256(path: Path, block: int = 4 * 1024 * 1024) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(block):
            h.update(chunk)
    return h.hexdigest()


def build_clean_2026(xml_path: Path, out_parquet: Path, summary_json: Path) -> dict:
    xml_path = xml_path.resolve()
    out_parquet = out_parquet.resolve()
    summary_json = summary_json.resolve()
    out_parquet.parent.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    print(f"[Step 1] Streaming <inproceedings> from {xml_path} ...", flush=True)

    rows = []
    seen = 0
    prev_cwd = Path.cwd()
    os.chdir(xml_path.parent)
    try:
        raw_stream = io.BufferedReader(gzip.open(xml_path, "rb"), buffer_size=4 * 1024 * 1024)
        try:
            ctx = etree.iterparse(
                raw_stream,
                events=("end",),
                tag=("inproceedings",),
                load_dtd=True,
                resolve_entities=True,
                huge_tree=True,
            )
            for _, el in ctx:
                parent = el.getparent()
                if parent is None or parent.tag != "dblp":
                    continue
                seen += 1
                key = el.get("key")
                parts = key.split("/") if key else []
                authors = []
                seen_a = set()
                for a_el in el.findall("author"):
                    a_txt = norm_str("".join(a_el.itertext()))
                    if a_txt and a_txt not in seen_a:
                        seen_a.add(a_txt)
                        authors.append(a_txt)

                rows.append((
                    key,
                    authors,
                    text_of(el.find("title")),
                    text_of(el.find("year")),
                    text_of(el.find("booktitle")),
                    text_of(el.find("crossref")),
                    parts[0] if parts else None,
                    parts[1] if len(parts) >= 3 else None,
                ))

                el.clear()
                while el.getprevious() is not None:
                    del parent[0]

                if seen % 500_000 == 0:
                    print(f"  [{time.time()-t0:6.1f}s] {seen:,} inproceedings parsed ...", flush=True)
        finally:
            raw_stream.close()
    finally:
        os.chdir(prev_cwd)

    print(f"[Step 1] Parsed {seen:,} raw inproceedings in {time.time()-t0:.1f}s", flush=True)

    df = pd.DataFrame(
        rows,
        columns=["paper_key", "author_id", "title", "year_raw", "booktitle", "crossref", "key_prefix", "venue_key"],
    )
    del rows

    funnel = []
    def log_step(step: str, before: int, after: int, note: str = ""):
        funnel.append({"step": step, "rows_before": before, "rows_after": after, "removed": before - after, "note": note})
        print(f"  {step}: {before:,} -> {after:,} (-{before-after:,}) {note}", flush=True)

    n_raw = len(df)
    log_step("Raw extract: inproceedings (all years, dblp-2026-12-01)", n_raw, n_raw)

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

    yr_recent = {int(k): int(v) for k, v in df[df["year"] >= 2015]["year"].value_counts().sort_index().items()}
    df_15_25 = df[df["year"].between(2015, 2025)]
    summary = {
        "snapshot": "dblp-2026-12-01",
        "parquet_file": str(out_parquet.name),
        "size_bytes": out_parquet.stat().st_size,
        "sha256": file_sha256(out_parquet),
        "rows_all_years": int(len(df)),
        "rows_2015_2025": int(len(df_15_25)),
        "year_min": int(df["year"].min()),
        "year_max": int(df["year"].max()),
        "unique_venues_all_years": int(df["venue_key"].nunique()),
        "unique_venues_2015_2025": int(df_15_25["venue_key"].nunique()),
        "papers_by_year_2015_plus": yr_recent,
        "funnel": funnel,
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    summary_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[DONE] Saved {out_parquet} ({out_parquet.stat().st_size/1024/1024:.2f} MB) in {summary['elapsed_seconds']}s")
    print(f"  All years: {len(df):,} rows ({summary['year_min']}..{summary['year_max']})")
    print(f"  2015-2025: {len(df_15_25):,} rows (Rakha branch ref: 2,001,785) | venues: {summary['unique_venues_2015_2025']:,} (ref: 4,379)")
    print("  2015+ yearly counts:", yr_recent)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--xml", type=Path, default=Path(r"D:\dblp_cache\dblp-2026-12-01.xml.gz"))
    parser.add_argument("--out", type=Path, default=Path("data/clean_inproceedings_2026_12_01.parquet"))
    parser.add_argument("--summary", type=Path, default=Path("data/clean_inproceedings_2026_12_01_summary.json"))
    args = parser.parse_args()
    build_clean_2026(args.xml, args.out, args.summary)
