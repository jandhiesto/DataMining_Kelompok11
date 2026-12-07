"""
Module src/clustermap_walini.py
ClusterMap Advisory — Studi Kasus Walini Science & Innovation City (ITB & Danantara).

Sumber data:
  1. Full-DBLP lokal 2015-2025 penuh (snapshot dblp-2026-12-01):
     - clean_inproceedings.parquet
     - article.parquet (dipisah: jurnal formal vs CoRR preprints; withdrawn dibersihkan)
     - data.parquet
     - proceedings.parquet
  2. OpenAlex REST API — Computer Science (fields/17).
"""

import gc
import time
import unicodedata
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import requests

BASE_URL = "https://api.openalex.org"
MAILTO = "clustermap.walini.research@itb.ac.id"
_SESSION = requests.Session()
_SESSION.headers.update({"User-Agent": f"ClusterMapAdvisory/1.0 (mailto:{MAILTO})"})

# Pemetaan venue_key kanonik terverifikasi ke 5 klaster digital/komputasi Walini
WALINI_CONF_VENUES = {
    "AI_Autonomous": ["nips", "iclr", "icml", "aaai", "ijcai", "cvpr", "iccv", "eccv", "acl", "emnlp"],
    "Robotics_EV_Control": ["icra", "iros", "corl", "itsc", "cdc", "amcc"],
    "HealthTech_BioAI": ["miccai", "embc", "isbi", "amia", "bibm"],
    "CyberPhysical_Mfg_Sec": ["iecon", "ccs", "sp", "uss", "ndss", "dac", "icc", "globecom"],
    "SmartAgri_EarthObs": ["igarss"],
}

WALINI_JOURNAL_VENUES = {
    "AI_Autonomous": ["pami", "tnn", "tip", "jmlr", "ijcv", "ai", "tacl", "tcyb", "kbs", "eswa"],
    "Robotics_EV_Control": ["ral", "tits", "tvt", "tac", "automatica", "tase", "ras", "trob", "ijrr"],
    "HealthTech_BioAI": ["bioinformatics", "neuroimage", "cbm", "bspc", "titb", "cmpb", "tmi", "mia", "jbi"],
    "CyberPhysical_Mfg_Sec": ["iotj", "tie", "tii", "twc", "tcom", "tifs", "tcad", "compsec", "jsac", "tdsc"],
    "SmartAgri_EarthObs": ["remotesensing", "tgrs", "staeors", "lgrs", "cea"],
}

KW_PATTERNS = {
    "AI_Autonomous": r"\b(?:llm|large language model|diffusion model|transformer|foundation model|autonomous driving|generative ai|vision-language|multimodal)\b",
    "Robotics_EV_Control": r"\b(?:robot|manipulat|electric vehicle|autonomous vehicle|uav|drone|lidar|slam|quadrotor|motion planning)\b",
    "HealthTech_BioAI": r"\b(?:medical imag|clinical|mri|ct scan|pathology|eeg|ecg|biomedical|cancer|radiology|surgical|healthcare|patient)\b",
    "CyberPhysical_Mfg_Sec": r"\b(?:cybersecurity|intrusion detection|malware|cryptograph|smart grid|industrial iot|digital twin|semiconductor|fpga|vulnerability|zero-trust)\b",
    "SmartAgri_EarthObs": r"\b(?:agriculture|crop|precision farming|remote sensing|satellite|earth observation|hyperspectral|vegetation|soil|yield prediction)\b",
}

# ==============================================================================
# HELPER UTILITIES
# ==============================================================================
def strip_dblp_suffix(name: str) -> str:
    if len(name) > 5 and name[-5] == " " and name[-4:].isdigit():
        return name[:-5].strip().lower()
    return name.strip().lower()

def normalize_name(name: str) -> str:
    s = name.strip().lower()
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return " ".join(s.split())

def short_id(openalex_uri: str) -> str:
    return openalex_uri.rstrip("/").split("/")[-1]

def oa_get(endpoint: str, params: dict | None = None, retries: int = 5) -> dict:
    url = f"{BASE_URL}/{endpoint.lstrip('/')}"
    q = dict(params or {})
    q["mailto"] = MAILTO
    for attempt in range(1, retries + 1):
        try:
            resp = _SESSION.get(url, params=q, timeout=30)
            if resp.status_code == 200:
                time.sleep(0.14)
                return resp.json()
            if resp.status_code in (429, 500, 502, 503, 504):
                time.sleep(min(2.0 * attempt, 10.0))
                continue
            raise RuntimeError(f"OpenAlex HTTP {resp.status_code}: {resp.text[:250]}")
        except requests.RequestException:
            if attempt == retries:
                raise
            time.sleep(min(2.0 * attempt, 10.0))
    raise RuntimeError(f"OpenAlex request gagal: {endpoint}")

def _resolve_cs_field_id() -> tuple[str, str]:
    data = oa_get("fields", {"search": "Computer Science", "per-page": 10})
    for item in data.get("results", []):
        if item.get("display_name", "").strip().lower() == "computer science":
            return short_id(item["id"]), item["display_name"]
    raise RuntimeError("Field Computer Science tidak ditemukan di OpenAlex.")

def _resolve_institution(query: str, country_code: str, must_contain: list[str] | None = None) -> dict:
    data = oa_get(
        "institutions",
        {
            "search": query,
            "filter": f"country_code:{country_code}",
            "per-page": 10,
            "sort": "works_count:desc",
            "select": "id,display_name,ror,country_code,type,works_count,geo",
        },
    )
    results = data.get("results", [])
    if must_contain:
        for r in results:
            dn = (r.get("display_name") or "").lower()
            if all(tok.lower() in dn for tok in must_contain):
                return r
    return results[0]

def _batch_fetch_institutions(inst_ids: list[str]) -> dict[str, dict]:
    out = {}
    clean_ids = [short_id(i) for i in inst_ids if i]
    for start in range(0, len(clean_ids), 50):
        chunk = clean_ids[start : start + 50]
        data = oa_get(
            "institutions",
            {
                "filter": "openalex:" + "|".join(chunk),
                "per-page": 50,
                "select": "id,display_name,country_code,type,works_count,geo,homepage_url,ror",
            },
        )
        for item in data.get("results", []):
            out[short_id(item["id"])] = item
    return out

def _batch_fetch_authors(author_ids: list[str]) -> dict[str, dict]:
    out = {}
    clean_ids = [short_id(i) for i in author_ids if i]
    for start in range(0, len(clean_ids), 50):
        chunk = clean_ids[start : start + 50]
        data = oa_get(
            "authors",
            {
                "filter": "openalex:" + "|".join(chunk),
                "per-page": 50,
                "select": "id,display_name,orcid,works_count,cited_by_count,summary_stats,last_known_institutions",
            },
        )
        for item in data.get("results", []):
            out[short_id(item["id"])] = item
    return out

def _works_count(filter_str: str) -> int:
    return int(oa_get("works", {"filter": filter_str, "per-page": 1, "select": "id"})["meta"]["count"])

def _works_group_by(filter_str: str, group_by: str) -> list[dict]:
    return oa_get("works", {"filter": filter_str, "group_by": group_by, "per-page": 200}).get("group_by", [])

# ==============================================================================
# PART 1: LOAD & AUDIT FULL-DBLP (2015-2025)
# ==============================================================================
def load_full_dblp(data_dir: Path | str = Path("../data")) -> tuple[dict, pd.DataFrame]:
    """Memuat 4 file Parquet Full-DBLP (2015-2025) dan mengembalikan bundle + tabel audit."""
    data_dir = Path(data_dir)
    t0 = time.perf_counter()

    df_in = pd.read_parquet(
        data_dir / "clean_inproceedings.parquet",
        columns=["paper_key", "author_id", "year", "venue_key", "venue_name", "is_workshop"],
    )
    df_in = df_in[df_in["year"].between(2015, 2025)].copy()

    df_art_raw = pd.read_parquet(
        data_dir / "article.parquet",
        columns=["paper_key", "author_id", "n_authors", "title", "year", "venue_key", "journal", "publtype", "is_corr", "is_informal"],
    )
    n_art_raw = int(df_art_raw["year"].between(2015, 2025).sum())
    valid_art = (
        df_art_raw["year"].between(2015, 2025)
        & (df_art_raw["n_authors"] > 0)
        & (~df_art_raw["publtype"].fillna("").str.contains("withdrawn", case=False))
    )
    df_art = df_art_raw.loc[valid_art].copy()
    n_art_dropped = n_art_raw - len(df_art)
    del df_art_raw
    gc.collect()

    df_jr = df_art[~df_art["is_informal"] & ~df_art["is_corr"]].copy()
    df_corr = df_art[df_art["is_corr"]].copy()
    del df_art
    gc.collect()

    df_data = pd.read_parquet(
        data_dir / "data.parquet",
        columns=["paper_key", "author_id", "n_authors", "title", "year", "publisher"],
    )
    df_data = df_data[df_data["year"].between(2015, 2025)].copy()

    df_proc = pd.read_parquet(
        data_dir / "proceedings.parquet",
        columns=["paper_key", "editors", "n_editors", "year", "venue_key", "booktitle"],
    )
    df_proc = df_proc[df_proc["year"].between(2015, 2025) & (df_proc["n_editors"] > 0)].copy()

    audit_df = pd.DataFrame(
        [
            {"Sumber Full-DBLP": "clean_inproceedings.parquet", "Peran": "Konferensi & Workshop (2015-2025)", "Jumlah Record": len(df_in), "Record Tahun 2025": int((df_in["year"] == 2025).sum())},
            {"Sumber Full-DBLP": "article.parquet (Formal)", "Peran": "Jurnal Peer-Reviewed (2015-2025)", "Jumlah Record": len(df_jr), "Record Tahun 2025": int((df_jr["year"] == 2025).sum())},
            {"Sumber Full-DBLP": "article.parquet (CoRR)", "Peran": "Preprint Frontier arXiv/CoRR (2015-2025)", "Jumlah Record": len(df_corr), "Record Tahun 2025": int((df_corr["year"] == 2025).sum())},
            {"Sumber Full-DBLP": "data.parquet", "Peran": "Artefak Dataset & Software (2015-2025)", "Jumlah Record": len(df_data), "Record Tahun 2025": int((df_data["year"] == 2025).sum())},
            {"Sumber Full-DBLP": "proceedings.parquet", "Peran": "Volume Prosiding Ber-Editor (2015-2025)", "Jumlah Record": len(df_proc), "Record Tahun 2025": int((df_proc["year"] == 2025).sum())},
        ]
    )
    bundle = {
        "inproc": df_in,
        "journals": df_jr,
        "corr": df_corr,
        "data": df_data,
        "proceedings": df_proc,
        "n_art_dropped": n_art_dropped,
        "elapsed_s": round(time.perf_counter() - t0, 1),
    }
    return bundle, audit_df

# ==============================================================================
# STEP 1: PROFIL 5 KLASTER DIGITAL WALINI & MOMENTUM VENUE
# ==============================================================================
def analyze_walini_clusters(bundle: dict) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Menghitung metrik 5 klaster digital Walini (Conf + Jurnal + CoRR + <data>) dan momentum venue."""
    df_in, df_jr, df_corr, df_data = bundle["inproc"], bundle["journals"], bundle["corr"], bundle["data"]

    c_map_in = {v: k for k, vs in WALINI_CONF_VENUES.items() for v in vs}
    c_map_jr = {v: k for k, vs in WALINI_JOURNAL_VENUES.items() for v in vs}

    sub_in = df_in[df_in["venue_key"].isin(c_map_in)][["paper_key", "author_id", "year", "venue_key"]].copy()
    sub_in["cluster"] = sub_in["venue_key"].map(c_map_in)
    sub_in["record_type"] = "inproceedings"

    sub_jr = df_jr[df_jr["venue_key"].isin(c_map_jr)][["paper_key", "author_id", "year", "venue_key", "journal"]].copy()
    sub_jr["cluster"] = sub_jr["venue_key"].map(c_map_jr)
    sub_jr["record_type"] = "journal"

    df_walini = pd.concat(
        [sub_in, sub_jr[["paper_key", "author_id", "year", "venue_key", "cluster", "record_type"]]],
        ignore_index=True,
    )

    yearly_comb = df_walini.groupby(["year", "cluster"])["paper_key"].count().unstack(fill_value=0)
    yearly_jr = sub_jr.groupby(["year", "cluster"])["paper_key"].count().unstack(fill_value=0)

    corr_20_21 = df_corr[df_corr["year"].between(2020, 2021)]["title"].fillna("")
    corr_24_25 = df_corr[df_corr["year"].between(2024, 2025)]["title"].fillna("")
    data_15_25 = df_data["title"].fillna("")

    rows = []
    for cl in WALINI_CONF_VENUES:
        sub = df_walini[df_walini["cluster"] == cl]
        p15, p24, p25 = int(yearly_comb.loc[2015, cl]), int(yearly_comb.loc[2024, cl]), int(yearly_comb.loc[2025, cl])
        j15, j25 = int(yearly_jr.loc[2015, cl]), int(yearly_jr.loc[2025, cl])

        n_in = int((sub["record_type"] == "inproceedings").sum())
        n_jr = int((sub["record_type"] == "journal").sum())
        uniq_a = len({a for lst in sub["author_id"] for a in lst})

        pat = KW_PATTERNS[cl]
        c_20_21 = int(corr_20_21.str.contains(pat, case=False, regex=True).sum())
        c_24_25 = int(corr_24_25.str.contains(pat, case=False, regex=True).sum())
        d_art = int(data_15_25.str.contains(pat, case=False, regex=True).sum())

        rows.append(
            {
                "cluster": cl,
                "total_15_25_comb": len(sub),
                "unique_authors_15_25": uniq_a,
                "conf_papers_15_25": n_in,
                "journal_papers_15_25": n_jr,
                "conf_share_pct": round(n_in / len(sub) * 100, 1),
                "journal_share_pct": round(n_jr / len(sub) * 100, 1),
                "cagr_15_25_comb_pct": round(((p25 / p15) ** (1 / 10) - 1) * 100, 2),
                "cagr_15_24_comb_pct": round(((p24 / p15) ** (1 / 9) - 1) * 100, 2),
                "journal_cagr_15_25_pct": round(((j25 / j15) ** (1 / 10) - 1) * 100, 2),
                "corr_preprints_24_25": c_24_25,
                "corr_surge_ratio": round(c_24_25 / c_20_21, 2) if c_20_21 > 0 else np.nan,
                "data_artifacts_15_25": d_art,
            }
        )
    step1_df = pd.DataFrame(rows).sort_values("total_15_25_comb", ascending=False).reset_index(drop=True)

    v_rows = []
    for src_df, mapping, rtype in [(sub_in, WALINI_CONF_VENUES, "conference"), (sub_jr, WALINI_JOURNAL_VENUES, "journal")]:
        for cl, vkeys in mapping.items():
            for vk in vkeys:
                s = src_df[src_df["venue_key"] == vk]
                p15, p24, p25 = int((s["year"] == 2015).sum()), int((s["year"] == 2024).sum()), int((s["year"] == 2025).sum())
                v_rows.append(
                    {
                        "cluster": cl,
                        "type": rtype,
                        "venue_key": vk,
                        "p_2015": p15,
                        "p_2024": p24,
                        "p_2025": p25,
                        "total_15_25": len(s),
                        "growth_15_25_pct": round((p25 - p15) / p15 * 100, 1) if p15 > 0 else np.nan,
                    }
                )
    vm_df = pd.DataFrame(v_rows).sort_values(["cluster", "growth_15_25_pct"], ascending=[True, False]).reset_index(drop=True)
    return step1_df, vm_df, df_walini

# ==============================================================================
# STEP 2: CO-LOCATION ZONING MATRIX (600 HA CORPORATE R&D)
# ==============================================================================
def compute_colocation_zoning(bundle: dict, df_walini: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Menghitung overlap penulis lintas-klaster, Jaccard, dan Lift pada populasi Full-DBLP 2015-2025."""
    all_auth = set()
    for lst in bundle["inproc"]["author_id"]:
        all_auth.update(lst)
    for lst in bundle["journals"]["author_id"]:
        all_auth.update(lst)
    n_all_authors = len(all_auth)
    del all_auth
    gc.collect()

    cluster_authors = {}
    for cl in WALINI_CONF_VENUES:
        s_a = set()
        for lst in df_walini.loc[df_walini["cluster"] == cl, "author_id"]:
            s_a.update(lst)
        cluster_authors[cl] = s_a

    rows = []
    cl_list = list(WALINI_CONF_VENUES.keys())
    for a in cl_list:
        for b in cl_list:
            if a == b:
                continue
            inter = len(cluster_authors[a] & cluster_authors[b])
            p_b_given_a = inter / len(cluster_authors[a])
            p_b = len(cluster_authors[b]) / n_all_authors
            lift = p_b_given_a / p_b
            jac = inter / len(cluster_authors[a] | cluster_authors[b])
            rows.append(
                {
                    "from_cluster": a,
                    "to_cluster": b,
                    "from_authors": len(cluster_authors[a]),
                    "to_authors": len(cluster_authors[b]),
                    "shared_authors": inter,
                    "pct_from_in_to": round(p_b_given_a * 100, 2),
                    "jaccard_pct": round(jac * 100, 2),
                    "lift": round(lift, 2),
                }
            )
    zoning_df = pd.DataFrame(rows).sort_values("pct_from_in_to", ascending=False).reset_index(drop=True)
    return zoning_df, n_all_authors

# ==============================================================================
# STEP 3: BENCHMARK 4 EKOSISTEM GLOBAL (OPENALEX CS 2015-2025)
# ==============================================================================
def run_openalex_ecosystem_benchmark() -> tuple[pd.DataFrame, pd.DataFrame, dict, str]:
    """Menjalankan benchmark 4 ekosistem global + baseline Indonesia via OpenAlex REST API."""
    cs_field_id, _ = _resolve_cs_field_id()
    base_cs = f"primary_topic.field.id:fields/{cs_field_id},is_retracted:false"

    inst_specs = {
        "ITB": ("Bandung Institute of Technology", "ID", ["bandung"]),
        "Telkom_Univ": ("Telkom University", "ID", ["telkom"]),
        "Unpad": ("Universitas Padjadjaran", "ID", ["padjadjaran"]),
        "Stanford": ("Stanford University", "US", ["stanford"]),
        "UC_Berkeley": ("University of California, Berkeley", "US", ["berkeley"]),
        "Univ_Tsukuba": ("University of Tsukuba", "JP", ["tsukuba"]),
        "AIST": ("National Institute of Advanced Industrial Science and Technology", "JP", ["industrial science"]),
        "NIMS": ("National Institute for Materials Science", "JP", ["materials science"]),
        "Paris_Saclay_Univ": ("Université Paris-Saclay", "FR", ["paris-saclay"]),
        "IP_Paris": ("Institut Polytechnique de Paris", "FR", ["polytechnique de paris"]),
        "INRIA": ("Inria", "FR", ["informatique"]),
    }

    resolved_insts = {}
    for alias, (q, cc, must) in inst_specs.items():
        r = _resolve_institution(q, cc, must)
        resolved_insts[alias] = {
            "id": short_id(r["id"]),
            "display_name": r["display_name"],
            "country_code": r.get("country_code"),
            "type": r.get("type"),
            "works_count": r.get("works_count"),
        }

    ecosystems = [
        ("ITB_Anchor_Only", "Anchor Utama Walini", f"authorships.institutions.id:{resolved_insts['ITB']['id']}"),
        ("Bandung_Hub_Walini", "ITB + Telkom Univ + Unpad", "authorships.institutions.id:" + "|".join([resolved_insts["ITB"]["id"], resolved_insts["Telkom_Univ"]["id"], resolved_insts["Unpad"]["id"]])),
        ("Indonesia_National", "Seluruh Institusi Indonesia", "authorships.institutions.country_code:ID"),
        ("Silicon_Valley_Core", "Stanford + UC Berkeley", "authorships.institutions.id:" + "|".join([resolved_insts["Stanford"]["id"], resolved_insts["UC_Berkeley"]["id"]])),
        ("Tsukuba_Science_City", "Univ. Tsukuba + AIST + NIMS", "authorships.institutions.id:" + "|".join([resolved_insts["Univ_Tsukuba"]["id"], resolved_insts["AIST"]["id"], resolved_insts["NIMS"]["id"]])),
        ("Paris_Saclay_Cluster", "Univ. Paris-Saclay + IP Paris + INRIA", "authorships.institutions.id:" + "|".join([resolved_insts["Paris_Saclay_Univ"]["id"], resolved_insts["IP_Paris"]["id"], resolved_insts["INRIA"]["id"]])),
    ]

    bench_rows, sf_rows = [], []
    for eco_name, eco_desc, scope_f in ecosystems:
        f_15_25 = f"{base_cs},publication_year:2015-2025,{scope_f}"
        f_21_25 = f"{base_cs},publication_year:2021-2025,{scope_f}"

        by_year = _works_group_by(f_15_25, "publication_year")
        yr_map = {int(g["key"]): int(g["count"]) for g in by_year if str(g["key"]).isdigit()}
        tot_15_25 = sum(yr_map.get(y, 0) for y in range(2015, 2026))
        tot_21_25 = sum(yr_map.get(y, 0) for y in range(2021, 2026))
        p2015, p2025 = yr_map.get(2015, 0), yr_map.get(2025, 0)

        comp_15_25 = _works_count(f"{f_15_25},authorships.institutions.type:company")
        comp_21_25 = _works_count(f"{f_21_25},authorships.institutions.type:company")
        intl_15_25 = _works_count(f"{f_15_25},countries_distinct_count:>1")
        hi50_15_25 = _works_count(f"{f_15_25},cited_by_count:>50")

        sf_groups = _works_group_by(f"{base_cs},publication_year:2018-2025,{scope_f}", "primary_topic.subfield.id")
        sf_tot = sum(int(g["count"]) for g in sf_groups)
        for g in sf_groups[:6]:
            sf_rows.append({"ecosystem": eco_name, "subfield": g["key_display_name"], "share_pct": round(100.0 * int(g["count"]) / max(sf_tot, 1), 2)})

        cagr_15_25 = ((p2025 / p2015) ** (1 / 10) - 1) * 100.0 if p2015 > 0 and p2025 > 0 else 0.0
        bench_rows.append(
            {
                "ecosystem": eco_name,
                "composition": eco_desc,
                "cs_papers_2015_2025": tot_15_25,
                "cagr_2015_2025_pct": round(cagr_15_25, 2),
                "with_company_2015_2025": comp_15_25,
                "industry_collab_pct_15_25": round(100.0 * comp_15_25 / max(tot_15_25, 1), 2),
                "industry_collab_pct_21_25": round(100.0 * comp_21_25 / max(tot_21_25, 1), 2),
                "intl_collab_pct": round(100.0 * intl_15_25 / max(tot_15_25, 1), 2),
                "high_impact_pct": round(100.0 * hi50_15_25 / max(tot_15_25, 1), 2),
            }
        )

    df_bench = pd.DataFrame(bench_rows)
    sf_pivot = pd.DataFrame(sf_rows).pivot(index="ecosystem", columns="subfield", values="share_pct").fillna(0.0)
    key_sf = [
        c
        for c in [
            "Artificial Intelligence",
            "Computer Vision and Pattern Recognition",
            "Information Systems",
            "Computer Networks and Communications",
            "Hardware and Architecture",
        ]
        if c in sf_pivot.columns
    ]
    return df_bench, sf_pivot[key_sf], resolved_insts, base_cs

# ==============================================================================
# STEP 4: PIPELINE WARM CORPORATE ANCHOR TENANTS (2018-2025 CS)
# ==============================================================================
def _extract_warm_companies(base_cs: str, scope_filter: str) -> tuple[pd.DataFrame, int]:
    f = f"{base_cs},publication_year:2018-2025,{scope_filter},authorships.institutions.type:company"
    total_comp = _works_count(f)
    groups = _works_group_by(f, "authorships.institutions.id")
    meta_map = _batch_fetch_institutions([short_id(g["key"]) for g in groups])

    rows = []
    for g in groups:
        iid = short_id(g["key"])
        info = meta_map.get(iid)
        if not info or info.get("type") != "company":
            continue
        rows.append(
            {
                "institution_id": iid,
                "company_name": info.get("display_name") or g.get("key_display_name"),
                "country_code": info.get("country_code") or "UNKNOWN",
                "city": (info.get("geo") or {}).get("city") or "",
                "is_domestic_id": info.get("country_code") == "ID",
                "coauthored_cs_papers_18_25": int(g["count"]),
                "scope_total_company_papers": total_comp,
            }
        )
    df = pd.DataFrame(rows).sort_values("coauthored_cs_papers_18_25", ascending=False).reset_index(drop=True)
    return df, total_comp

def fetch_warm_corporate_tenants(base_cs: str, itb_id: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    """Mengambil daftar Warm Corporate Tenants terverifikasi (Indonesia, ITB Direct, ASEAN-5)."""
    df_id, tot_id = _extract_warm_companies(base_cs, "authorships.institutions.country_code:ID")
    df_itb, tot_itb = _extract_warm_companies(base_cs, f"authorships.institutions.id:{itb_id}")
    df_asean, tot_asean = _extract_warm_companies(base_cs, "authorships.institutions.country_code:ID|SG|MY|TH|VN")

    itb_map = dict(zip(df_itb["institution_id"], df_itb["coauthored_cs_papers_18_25"]))
    asean_map = dict(zip(df_asean["institution_id"], df_asean["coauthored_cs_papers_18_25"]))
    id_map = dict(zip(df_id["institution_id"], df_id["coauthored_cs_papers_18_25"]))

    df_id["itb_coauthored_papers_18_25"] = df_id["institution_id"].map(itb_map).fillna(0).astype(int)
    df_id["asean_coauthored_papers_18_25"] = df_id["institution_id"].map(asean_map).fillna(0).astype(int)
    df_asean["indonesia_coauthored_papers_18_25"] = df_asean["institution_id"].map(id_map).fillna(0).astype(int)

    totals = {"id_papers": tot_id, "itb_papers": tot_itb, "asean_papers": tot_asean}
    return df_id, df_itb, df_asean, totals

# ==============================================================================
# STEP 5: MITRA GLOBAL ITB & BRIDGE SCIENTISTS (OPENALEX dan DBLP)
# ==============================================================================
def fetch_partners_and_bridge_scientists(
    base_cs: str,
    itb_id: str,
    bundle: dict,
    df_walini: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, int]:
    """Mengidentifikasi mitra universitas global ITB dan cross-match Bridge Scientists ke DBLP 2015-2025."""
    # 5A. Mitra Global ITB
    p_groups = _works_group_by(f"{base_cs},publication_year:2018-2025,authorships.institutions.id:{itb_id}", "authorships.institutions.id")
    p_meta = _batch_fetch_institutions([short_id(g["key"]) for g in p_groups[:120]])

    p_rows = []
    for g in p_groups[:120]:
        iid = short_id(g["key"])
        info = p_meta.get(iid)
        if not info or iid == itb_id or info.get("country_code") == "ID":
            continue
        p_rows.append(
            {
                "partner_name": info.get("display_name") or g.get("key_display_name"),
                "country_code": info.get("country_code") or "UNKNOWN",
                "type": info.get("type") or "",
                "city": (info.get("geo") or {}).get("city") or "",
                "itb_coauthored_cs_papers_18_25": int(g["count"]),
            }
        )
    df_partners = pd.DataFrame(p_rows).sort_values("itb_coauthored_cs_papers_18_25", ascending=False).reset_index(drop=True)

    # 5B. Indeks Multi-Sinyal Penulis Full-DBLP 2015-2025 (In-Memory)
    author_prof = {}
    for cl, rtype, lst in zip(df_walini["cluster"], df_walini["record_type"], df_walini["author_id"]):
        for a in lst:
            k = normalize_name(strip_dblp_suffix(a))
            rec = author_prof.get(k)
            if rec is None:
                rec = [0, 0, 0, 0, set()]  # conf, journal, editor, data, clusters
                author_prof[k] = rec
            rec[0 if rtype == "inproceedings" else 1] += 1
            rec[4].add(cl)

    for eds in bundle["proceedings"]["editors"]:
        for e in eds:
            k = normalize_name(strip_dblp_suffix(e))
            if k in author_prof:
                author_prof[k][2] += 1

    for lst in bundle["data"]["author_id"]:
        for a in lst:
            k = normalize_name(strip_dblp_suffix(a))
            if k in author_prof:
                author_prof[k][3] += 1

    # Cross-Match Kandidat OpenAlex
    grp_id_comp = _works_group_by(f"{base_cs},publication_year:2018-2025,authorships.institutions.country_code:ID,authorships.institutions.type:company", "authorships.author.id")[:100]
    grp_itb = _works_group_by(f"{base_cs},publication_year:2018-2025,authorships.institutions.id:{itb_id}", "authorships.author.id")[:100]

    id_comp_cnt = {short_id(g["key"]): int(g["count"]) for g in grp_id_comp}
    itb_cnt = {short_id(g["key"]): int(g["count"]) for g in grp_itb}
    all_aids = list(dict.fromkeys(list(id_comp_cnt.keys()) + list(itb_cnt.keys())))
    auth_meta = _batch_fetch_authors(all_aids)

    b_rows = []
    for aid in all_aids:
        info = auth_meta.get(aid)
        if not info:
            continue
        dname = info.get("display_name") or ""
        lki = info.get("last_known_institutions") or []
        inst_names = [i.get("display_name", "") for i in lki if i.get("display_name")]
        inst_ccs = list(dict.fromkeys(i.get("country_code", "") for i in lki if i.get("country_code")))
        rec = author_prof.get(normalize_name(dname))
        stats = info.get("summary_stats") or {}
        b_rows.append(
            {
                "display_name": dname,
                "last_institutions": "; ".join(inst_names[:2]),
                "country_codes": ", ".join(inst_ccs),
                "is_id_affiliated": "ID" in inst_ccs,
                "oa_id_comp_18_25": id_comp_cnt.get(aid, 0),
                "oa_itb_18_25": itb_cnt.get(aid, 0),
                "oa_h_index": int(stats.get("h_index") or 0),
                "dblp_matched": rec is not None,
                "dblp_conf": rec[0] if rec else 0,
                "dblp_journal": rec[1] if rec else 0,
                "dblp_editor": rec[2] if rec else 0,
                "dblp_data": rec[3] if rec else 0,
                "walini_clusters": ", ".join(sorted(rec[4])) if rec else "",
            }
        )

    df_bridge = pd.DataFrame(b_rows)
    df_bridge["dblp_total"] = df_bridge["dblp_conf"] + df_bridge["dblp_journal"]
    df_bridge = df_bridge.sort_values(
        by=["dblp_matched", "oa_id_comp_18_25", "dblp_total", "oa_h_index"],
        ascending=[False, False, False, False],
    ).reset_index(drop=True)
    return df_partners, df_bridge, len(author_prof)
