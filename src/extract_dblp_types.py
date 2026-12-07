"""
Module src/extract_dblp_types.py
Single-pass streaming extractor for DBLP XML releases (e.g. dblp-2026-12-01.xml or .xml.gz)
into separate Parquet files per record type (`article`, `data`, `proceedings`, and optionally
`inproceedings`).

Designed to follow the exact conventions of `Notebook-dblp_2025_12_01.ipynb` (Kelompok 11):
- Strict DTD entity resolution (`load_dtd=True, resolve_entities=True, huge_tree=True`)
- Memory-safe streaming (`el.clear()` + ancestor pruning + chunked `ParquetWriter`)
- Consistent Unicode NFC normalization, author/editor deduplication, nullable int16 `year`,
  and canonical `key_prefix` / `venue_key` extraction
- Writes a reproducible provenance & checksum JSON summary (`extract_dblp_types_summary.json`)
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
from collections import Counter
from pathlib import Path
from typing import Dict, Iterable, List, Optional

import pyarrow as pa
import pyarrow.parquet as pq
from lxml import etree

SUPPORTED_TYPES = ("article", "data", "proceedings", "inproceedings")
WS_RE = re.compile(r"\bworkshops?\b|@", re.IGNORECASE)


def norm_str(s: Optional[str]) -> Optional[str]:
    """Normalize Unicode NFC, collapse internal whitespace, and strip."""
    if s is None:
        return None
    out = " ".join(unicodedata.normalize("NFC", str(s)).split())
    return out if out else None


def text_of(el: Optional[etree._Element]) -> Optional[str]:
    """Extract all text inside an element including inline tags (<i>, <sub>, <sup>, <tt>)."""
    if el is None:
        return None
    return norm_str("".join(el.itertext()))


def dedupe_norm_list(elements: Iterable[etree._Element]) -> List[str]:
    """Extract normalized non-empty strings from elements, deduplicated preserving order."""
    seen = set()
    out: List[str] = []
    for el in elements:
        val = text_of(el)
        if val and val not in seen:
            seen.add(val)
            out.append(val)
    return out


def parse_year(year_raw: Optional[str]) -> Optional[int]:
    if year_raw and year_raw.isdigit():
        val = int(year_raw)
        if 1900 <= val <= 2100:
            return val
    return None


def split_key(key: Optional[str]) -> tuple[Optional[str], Optional[str]]:
    if not key:
        return None, None
    parts = key.split("/")
    key_prefix = norm_str(parts[0]) if parts else None
    venue_key = norm_str(parts[1]) if len(parts) >= 3 else None
    return key_prefix, venue_key


def file_hash(path: Path, algo: str = "sha256", block_size: int = 4 * 1024 * 1024) -> str:
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        while chunk := f.read(block_size):
            h.update(chunk)
    return h.hexdigest()


SCHEMAS: Dict[str, pa.Schema] = {
    "article": pa.schema([
        ("paper_key", pa.string()),
        ("author_id", pa.list_(pa.string())),
        ("n_authors", pa.int16()),
        ("title", pa.string()),
        ("year", pa.int16()),
        ("year_raw", pa.string()),
        ("journal", pa.string()),
        ("volume", pa.string()),
        ("number", pa.string()),
        ("pages", pa.string()),
        ("month", pa.string()),
        ("publtype", pa.string()),
        ("mdate", pa.string()),
        ("ee", pa.list_(pa.string())),
        ("url", pa.string()),
        ("stream", pa.string()),
        ("crossref", pa.string()),
        ("key_prefix", pa.string()),
        ("venue_key", pa.string()),
        ("is_corr", pa.bool_()),
        ("is_informal", pa.bool_()),
    ]),
    "data": pa.schema([
        ("paper_key", pa.string()),
        ("author_id", pa.list_(pa.string())),
        ("n_authors", pa.int16()),
        ("title", pa.string()),
        ("year", pa.int16()),
        ("year_raw", pa.string()),
        ("month", pa.string()),
        ("publisher", pa.string()),
        ("stream", pa.string()),
        ("publtype", pa.string()),
        ("mdate", pa.string()),
        ("ee", pa.list_(pa.string())),
        ("rel_uri", pa.string()),
        ("rel_type", pa.string()),
        ("rel_label", pa.string()),
        ("rel_text", pa.string()),
        ("crossref", pa.string()),
        ("key_prefix", pa.string()),
        ("venue_key", pa.string()),
    ]),
    "proceedings": pa.schema([
        ("paper_key", pa.string()),
        ("editors", pa.list_(pa.string())),
        ("n_editors", pa.int16()),
        ("author_id", pa.list_(pa.string())),
        ("title", pa.string()),
        ("booktitle", pa.string()),
        ("year", pa.int16()),
        ("year_raw", pa.string()),
        ("publisher", pa.string()),
        ("series", pa.string()),
        ("volume", pa.string()),
        ("number", pa.string()),
        ("isbn", pa.list_(pa.string())),
        ("ee", pa.list_(pa.string())),
        ("url", pa.string()),
        ("note", pa.string()),
        ("address", pa.string()),
        ("stream", pa.string()),
        ("publtype", pa.string()),
        ("mdate", pa.string()),
        ("key_prefix", pa.string()),
        ("venue_key", pa.string()),
        ("is_workshop", pa.bool_()),
    ]),
    "inproceedings": pa.schema([
        ("paper_key", pa.string()),
        ("author_id", pa.list_(pa.string())),
        ("n_authors", pa.int16()),
        ("title", pa.string()),
        ("year", pa.int16()),
        ("year_raw", pa.string()),
        ("booktitle", pa.string()),
        ("crossref", pa.string()),
        ("pages", pa.string()),
        ("ee", pa.list_(pa.string())),
        ("url", pa.string()),
        ("publtype", pa.string()),
        ("mdate", pa.string()),
        ("key_prefix", pa.string()),
        ("venue_key", pa.string()),
        ("is_workshop", pa.bool_()),
    ]),
}


def parse_article(el: etree._Element) -> dict:
    key = norm_str(el.get("key"))
    key_prefix, venue_key = split_key(key)
    authors = dedupe_norm_list(el.findall("author"))
    year_raw = text_of(el.find("year"))
    publtype = norm_str(el.get("publtype"))
    return {
        "paper_key": key,
        "author_id": authors,
        "n_authors": len(authors),
        "title": text_of(el.find("title")),
        "year": parse_year(year_raw),
        "year_raw": year_raw,
        "journal": text_of(el.find("journal")),
        "volume": text_of(el.find("volume")),
        "number": text_of(el.find("number")),
        "pages": text_of(el.find("pages")),
        "month": text_of(el.find("month")),
        "publtype": publtype,
        "mdate": norm_str(el.get("mdate")),
        "ee": dedupe_norm_list(el.findall("ee")),
        "url": text_of(el.find("url")),
        "stream": text_of(el.find("stream")),
        "crossref": text_of(el.find("crossref")),
        "key_prefix": key_prefix,
        "venue_key": venue_key,
        "is_corr": (venue_key == "corr"),
        "is_informal": bool(publtype and "informal" in publtype.lower()),
    }


def parse_data(el: etree._Element) -> dict:
    key = norm_str(el.get("key"))
    key_prefix, venue_key = split_key(key)
    authors = dedupe_norm_list(el.findall("author"))
    year_raw = text_of(el.find("year"))
    rel = el.find("rel")
    return {
        "paper_key": key,
        "author_id": authors,
        "n_authors": len(authors),
        "title": text_of(el.find("title")),
        "year": parse_year(year_raw),
        "year_raw": year_raw,
        "month": text_of(el.find("month")),
        "publisher": text_of(el.find("publisher")),
        "stream": text_of(el.find("stream")),
        "publtype": norm_str(el.get("publtype")),
        "mdate": norm_str(el.get("mdate")),
        "ee": dedupe_norm_list(el.findall("ee")),
        "rel_uri": norm_str(rel.get("uri")) if rel is not None else None,
        "rel_type": norm_str(rel.get("type")) if rel is not None else None,
        "rel_label": norm_str(rel.get("label")) if rel is not None else None,
        "rel_text": text_of(rel),
        "crossref": text_of(el.find("crossref")),
        "key_prefix": key_prefix,
        "venue_key": venue_key,
    }


def parse_proceedings(el: etree._Element) -> dict:
    key = norm_str(el.get("key"))
    key_prefix, venue_key = split_key(key)
    editors = dedupe_norm_list(el.findall("editor"))
    authors = dedupe_norm_list(el.findall("author"))
    year_raw = text_of(el.find("year"))
    booktitle = text_of(el.find("booktitle"))
    title = text_of(el.find("title"))
    publishers = dedupe_norm_list(el.findall("publisher"))
    ws_target = booktitle or title or ""
    return {
        "paper_key": key,
        "editors": editors,
        "n_editors": len(editors),
        "author_id": authors,
        "title": title,
        "booktitle": booktitle,
        "year": parse_year(year_raw),
        "year_raw": year_raw,
        "publisher": "; ".join(publishers) if publishers else None,
        "series": text_of(el.find("series")),
        "volume": text_of(el.find("volume")),
        "number": text_of(el.find("number")),
        "isbn": dedupe_norm_list(el.findall("isbn")),
        "ee": dedupe_norm_list(el.findall("ee")),
        "url": text_of(el.find("url")),
        "note": text_of(el.find("note")),
        "address": text_of(el.find("address")),
        "stream": text_of(el.find("stream")),
        "publtype": norm_str(el.get("publtype")),
        "mdate": norm_str(el.get("mdate")),
        "key_prefix": key_prefix,
        "venue_key": venue_key,
        "is_workshop": bool(WS_RE.search(ws_target)),
    }


def parse_inproceedings(el: etree._Element) -> dict:
    key = norm_str(el.get("key"))
    key_prefix, venue_key = split_key(key)
    authors = dedupe_norm_list(el.findall("author"))
    year_raw = text_of(el.find("year"))
    booktitle = text_of(el.find("booktitle"))
    return {
        "paper_key": key,
        "author_id": authors,
        "n_authors": len(authors),
        "title": text_of(el.find("title")),
        "year": parse_year(year_raw),
        "year_raw": year_raw,
        "booktitle": booktitle,
        "crossref": text_of(el.find("crossref")),
        "pages": text_of(el.find("pages")),
        "ee": dedupe_norm_list(el.findall("ee")),
        "url": text_of(el.find("url")),
        "publtype": norm_str(el.get("publtype")),
        "mdate": norm_str(el.get("mdate")),
        "key_prefix": key_prefix,
        "venue_key": venue_key,
        "is_workshop": bool(booktitle and WS_RE.search(booktitle)),
    }


PARSERS = {
    "article": parse_article,
    "data": parse_data,
    "proceedings": parse_proceedings,
    "inproceedings": parse_inproceedings,
}


def inspect_header_and_dtd(xml_path: Path) -> tuple[str, Path]:
    """Read DOCTYPE declaration from .xml or .xml.gz and verify the sibling DTD exists."""
    if xml_path.suffix == ".gz":
        import gzip
        with gzip.open(xml_path, "rb") as f:
            head = f.read(4096).decode("latin-1")
    else:
        with open(xml_path, "rb") as f:
            head = f.read(4096).decode("latin-1")

    m = re.search(r'<!DOCTYPE\s+(\w+)\s+SYSTEM\s+"([^"]+)"', head)
    if m is None:
        raise RuntimeError(f"DOCTYPE ... SYSTEM declaration not found in {xml_path}")
    root_tag, dtd_name = m.group(1), m.group(2)
    dtd_path = xml_path.parent / dtd_name
    if not dtd_path.is_file():
        raise FileNotFoundError(
            f"Required DTD '{dtd_name}' not found next to {xml_path} (expected: {dtd_path})"
        )
    return root_tag, dtd_path


def extract_types(
    xml_path: Path,
    out_dir: Path,
    target_types: List[str],
    year_min: Optional[int] = None,
    year_max: Optional[int] = None,
    chunk_rows: int = 100_000,
    compression: str = "zstd",
    max_records: Optional[int] = None,
    summary_name: str = "extract_dblp_types_summary.json",
) -> dict:
    orig_out_dir = out_dir
    xml_path = xml_path.resolve()
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    root_tag, dtd_path = inspect_header_and_dtd(xml_path)
    print(f"[Config] XML  : {xml_path} ({xml_path.stat().st_size:,} bytes)")
    print(f"[Config] DTD  : {dtd_path}")
    print(f"[Config] Types: {', '.join(target_types)}")
    print(f"[Config] Years: {year_min or 'ALL'} .. {year_max or 'ALL'} | Compression: {compression}")

    target_set = set(target_types)
    all_rec_tags = (
        "article", "inproceedings", "proceedings", "book",
        "incollection", "phdthesis", "mastersthesis", "www", "person", "data",
    )

    writers: Dict[str, pq.ParquetWriter] = {}
    tmp_paths: Dict[str, Path] = {}
    final_paths: Dict[str, Path] = {}
    buffers: Dict[str, List[dict]] = {t: [] for t in target_types}
    kept_counts: Counter = Counter()
    year_stats: Dict[str, Counter] = {t: Counter() for t in target_types}
    missing_year: Counter = Counter()
    type_counts: Counter = Counter()

    for t in target_types:
        final_p = out_dir / f"{t}.parquet"
        tmp_p = out_dir / f"{t}.parquet.tmp"
        final_paths[t] = final_p
        tmp_paths[t] = tmp_p
        writers[t] = pq.ParquetWriter(tmp_p, SCHEMAS[t], compression=compression)

    def flush(t: str) -> None:
        buf = buffers[t]
        if buf:
            tbl = pa.Table.from_pylist(buf, schema=SCHEMAS[t])
            writers[t].write_table(tbl)
            buffers[t] = []

    t0 = time.time()
    total_records = 0
    prev_cwd = Path.cwd()

    try:
        # Ensure libxml2 resolves relative SYSTEM DTD paths in xml_path.parent even when streaming gzip
        os.chdir(xml_path.parent)
        if xml_path.suffix == ".gz":
            raw_stream = io.BufferedReader(gzip.open(xml_path, "rb"), buffer_size=4 * 1024 * 1024)
            source = raw_stream
        else:
            raw_stream = None
            source = str(xml_path)

        try:
            ctx = etree.iterparse(
                source,
                events=("end",),
                tag=all_rec_tags,
                load_dtd=True,
                resolve_entities=True,
                huge_tree=True,
            )
            for _, el in ctx:
                parent = el.getparent()
                if parent is None or parent.tag != root_tag:
                    continue

                tag = el.tag
                total_records += 1
                type_counts[tag] += 1

                if tag in target_set:
                    rec = PARSERS[tag](el)
                    yr = rec["year"]
                    if yr is None:
                        missing_year[tag] += 1
                        keep = (year_min is None and year_max is None)
                    else:
                        year_stats[tag][yr] += 1
                        keep = (
                            (year_min is None or yr >= year_min)
                            and (year_max is None or yr <= year_max)
                        )
                    if keep:
                        buffers[tag].append(rec)
                        kept_counts[tag] += 1
                        if len(buffers[tag]) >= chunk_rows:
                            flush(tag)

                el.clear()
                while el.getprevious() is not None:
                    del parent[0]

                if total_records % 1_000_000 == 0:
                    kept_str = ", ".join(f"{t}={kept_counts[t]:,}" for t in target_types)
                    print(f"  [{time.time() - t0:6.1f}s] {total_records:>10,} records | {kept_str}", flush=True)

                if max_records and total_records >= max_records:
                    break

            for t in target_types:
                flush(t)
        finally:
            if raw_stream is not None:
                raw_stream.close()
    finally:
        os.chdir(prev_cwd)
        for w in writers.values():
            w.close()

    elapsed = round(time.time() - t0, 1)
    print(f"[Done] Processed {total_records:,} total XML records in {elapsed:.1f}s")

    outputs_meta: Dict[str, dict] = {}
    for t in target_types:
        tmp_paths[t].replace(final_paths[t])
        pf = pq.ParquetFile(final_paths[t])
        yrs = sorted(year_stats[t].keys())
        outputs_meta[t] = {
            "parquet_file": str(orig_out_dir / f"{t}.parquet").replace("\\", "/"),
            "size_bytes": final_paths[t].stat().st_size,
            "sha256": file_hash(final_paths[t], "sha256"),
            "rows_written": pf.metadata.num_rows,
            "rows_in_xml": type_counts[t],
            "missing_or_invalid_year": missing_year[t],
            "year_min_observed": yrs[0] if yrs else None,
            "year_max_observed": yrs[-1] if yrs else None,
            "columns": SCHEMAS[t].names,
            "num_row_groups": pf.metadata.num_row_groups,
        }
        print(
            f"  -> {final_paths[t]}: {pf.metadata.num_rows:,} rows | "
            f"{final_paths[t].stat().st_size / (1024 * 1024):.2f} MB | "
            f"years {outputs_meta[t]['year_min_observed']}..{outputs_meta[t]['year_max_observed']}"
        )

    snapshot_name = xml_path.name
    for suf in (".gz", ".xml"):
        if snapshot_name.endswith(suf):
            snapshot_name = snapshot_name[: -len(suf)]

    md5_file = xml_path.with_name(xml_path.name + ".md5")
    source_md5 = file_hash(xml_path, "md5")
    md5_match = None
    if md5_file.is_file():
        expected_md5 = md5_file.read_text(encoding="utf-8").strip().split()[0]
        md5_match = (source_md5 == expected_md5)

    summary = {
        "snapshot": snapshot_name,
        "source_file": xml_path.name,
        "source_size_bytes": xml_path.stat().st_size,
        "source_md5": source_md5,
        "source_md5_verified": md5_match,
        "dtd": dtd_path.name,
        "year_filter": [year_min, year_max] if (year_min or year_max) else "all_years",
        "compression": compression,
        "extracted_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "elapsed_seconds": elapsed,
        "total_xml_records": total_records,
        "all_record_type_counts": dict(sorted(type_counts.items())),
        "outputs": outputs_meta,
    }

    summary_path = out_dir / summary_name
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[Summary] Written to {summary_path}")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Stream-extract DBLP XML record types into individual Parquet files."
    )
    parser.add_argument(
        "--xml",
        type=Path,
        default=Path(os.environ.get("DBLP_XML_PATH", r"D:\dblp_cache\dblp-2026-12-01.xml.gz")),
        help="Path to DBLP .xml or .xml.gz file (matching .dtd must be in the same folder).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("data"),
        help="Output directory for generated Parquet files and summary JSON.",
    )
    parser.add_argument(
        "--types",
        nargs="+",
        choices=SUPPORTED_TYPES,
        default=["article", "data", "proceedings"],
        help="Record types to extract (1 separate Parquet file per type).",
    )
    parser.add_argument("--year-min", type=int, default=None, help="Optional min year filter (inclusive).")
    parser.add_argument("--year-max", type=int, default=None, help="Optional max year filter (inclusive).")
    parser.add_argument("--chunk-rows", type=int, default=100_000, help="Rows buffered per write chunk.")
    parser.add_argument("--compression", type=str, default="zstd", help="Parquet compression codec.")
    parser.add_argument("--max-records", type=int, default=None, help="Optional limit for quick smoke tests.")
    args = parser.parse_args()

    extract_types(
        xml_path=args.xml,
        out_dir=args.out_dir,
        target_types=args.types,
        year_min=args.year_min,
        year_max=args.year_max,
        chunk_rows=args.chunk_rows,
        compression=args.compression,
        max_records=args.max_records,
    )


if __name__ == "__main__":
    main()
