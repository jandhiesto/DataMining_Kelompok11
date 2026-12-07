"""
Module src/clustermap_walini_visuals.py
Modul visualisasi terpisah (in-memory, menerima DataFrame langsung tanpa baca CSV)
untuk ClusterMap Advisory — Studi Kasus Walini Science & Innovation City.

Menyediakan 4 fungsi grafik eksekutif:
  - plot_walini_clusters(step1_df)
  - plot_colocation_zoning(zoning_df, n_all_authors)
  - plot_ecosystem_benchmark(df_bench)
  - plot_warm_anchor_tenants(df_warm_id, df_warm_asean)
"""

from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

CLUSTER_LABELS = {
    "AI_Autonomous": "AI & Autonomous\nSystems",
    "CyberPhysical_Mfg_Sec": "Cyber-Physical,\nMfg & Security",
    "Robotics_EV_Control": "Robotics, EV &\nControl",
    "SmartAgri_EarthObs": "Smart Agri &\nEarth Obs.",
    "HealthTech_BioAI": "HealthTech &\nBio-AI",
}

CLUSTER_SHORT = {
    "AI_Autonomous": "AI & Auto",
    "Robotics_EV_Control": "Robotics/EV",
    "CyberPhysical_Mfg_Sec": "Cyber/Mfg",
    "HealthTech_BioAI": "HealthTech",
    "SmartAgri_EarthObs": "SmartAgri",
}


def apply_executive_style(dpi: int = 130) -> None:
    """Menerapkan tema matplotlib bersih bergaya laporan eksekutif."""
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.9,
            "axes.titlesize": 11.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 10.0,
            "xtick.labelsize": 9.2,
            "ytick.labelsize": 9.2,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "figure.dpi": dpi,
        }
    )


def _finalize_fig(fig: plt.Figure, save_path: Path | str | None = None, show: bool = True) -> plt.Figure | None:
    if save_path is not None:
        fig.savefig(save_path, dpi=300)
    if show:
        plt.show()
        plt.close(fig)
        return None
    plt.close(fig)
    return fig


def plot_walini_clusters(
    step1_df: pd.DataFrame,
    save_path: Path | str | None = None,
    show: bool = True,
) -> plt.Figure:
    """Grafik 1: Volume Conf vs Jurnal, CAGR 2015-2025, lonjakan CoRR, dan artefak <data>."""
    apply_executive_style()
    df = step1_df.sort_values("total_15_25_comb", ascending=True).reset_index(drop=True)
    labels = [CLUSTER_LABELS[c] for c in df["cluster"]]
    y = np.arange(len(df))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.2, 6.8), gridspec_kw={"width_ratios": [1.14, 1.0]})

    conf_k = df["conf_papers_15_25"] / 1000.0
    jour_k = df["journal_papers_15_25"] / 1000.0
    ax1.barh(y, conf_k, height=0.56, color="#1D4ED8", label="Konferensi (inproceedings 15–25)")
    ax1.barh(y, jour_k, left=conf_k, height=0.56, color="#0D9488", label="Jurnal Peer-Reviewed (article 15–25)")

    for i, row in df.iterrows():
        tot_k = row["total_15_25_comb"] / 1000.0
        if row["conf_share_pct"] >= 18:
            ax1.text(conf_k.iloc[i] / 2, i, f"{row['conf_share_pct']:.0f}%", ha="center", va="center", color="white", fontsize=8.8, fontweight="bold")
        if row["journal_share_pct"] >= 18:
            ax1.text(conf_k.iloc[i] + jour_k.iloc[i] / 2, i, f"{row['journal_share_pct']:.0f}%", ha="center", va="center", color="white", fontsize=8.8, fontweight="bold")
        ax1.text(tot_k + 3.5, i, f"{int(row['total_15_25_comb']):,}\n({int(row['unique_authors_15_25']):,} penulis)", ha="left", va="center", fontsize=8.3, color="#1E293B", fontweight="bold")

    ax1.set_yticks(y)
    ax1.set_yticklabels(labels, fontweight="bold", color="#0F172A")
    ax1.set_xlim(0, 286)
    ax1.set_xlabel("Total Publikasi 2015–2025 (Ribu Paper)")
    ax1.set_title("A. Volume & Komposisi Konferensi vs Jurnal (2015–2025)", pad=28, loc="left", color="#0F172A")
    ax1.grid(axis="x", linestyle="--", alpha=0.4, color="#94A3B8")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="lower left", bbox_to_anchor=(0.0, 1.01), ncol=2, frameon=False, fontsize=8.6)

    h = 0.31
    ax2.barh(y + h / 2, df["cagr_15_25_comb_pct"], height=h, color="#2563EB", label="CAGR Gabungan Conf+Jurnal (15–25)")
    ax2.barh(y - h / 2, df["journal_cagr_15_25_pct"], height=h, color="#F59E0B", label="CAGR Jurnal Formal Penuh (15–25)")
    for i, row in df.iterrows():
        suffix = "*" if row["cluster"] in ("SmartAgri_EarthObs", "HealthTech_BioAI") else ""
        ax2.text(row["cagr_15_25_comb_pct"] + 0.45, i + h / 2, f"{row['cagr_15_25_comb_pct']:.1f}%{suffix}", va="center", ha="left", fontsize=8.5, color="#1E40AF", fontweight="bold")
        ax2.text(row["journal_cagr_15_25_pct"] + 0.45, i - h / 2, f"{row['journal_cagr_15_25_pct']:.1f}%", va="center", ha="left", fontsize=8.5, color="#B45309", fontweight="bold")
        bg = "#FEF2F2" if row["corr_surge_ratio"] >= 5 else "#F8FAFC"
        ec = "#DC2626" if row["corr_surge_ratio"] >= 5 else "#CBD5E1"
        tc = "#991B1B" if row["corr_surge_ratio"] >= 5 else "#334155"
        ax2.text(24.4, i, f"CoRR 24-25: {row['corr_surge_ratio']:.1f}x\n<data>: {int(row['data_artifacts_15_25'])}", va="center", ha="left", fontsize=8.2, color=tc, fontweight="bold", bbox=dict(boxstyle="round,pad=0.35", facecolor=bg, edgecolor=ec, linewidth=0.9))

    ax2.set_yticks(y)
    ax2.set_yticklabels([""] * len(y))
    ax2.set_xlim(0, 35.8)
    ax2.set_xlabel("Compound Annual Growth Rate — CAGR (%)")
    ax2.set_title("B. Laju Pertumbuhan (CAGR) & Sinyal Frontier (CoRR + <data>)", pad=28, loc="left", color="#0F172A")
    ax2.grid(axis="x", linestyle="--", alpha=0.4, color="#94A3B8")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="lower left", bbox_to_anchor=(0.0, 1.01), ncol=2, frameon=False, fontsize=8.4)

    fig.suptitle("Analisis Full-DBLP 5 Klaster Digital Walini (2015–2025 Penuh): Bukti Perlunya Jurnal, Preprint CoRR, & <data>", fontsize=13.4, fontweight="bold", color="#0F172A", y=0.98)
    fig.text(
        0.5,
        0.014,
        "Sumber: Full-DBLP lokal 2015–2025 penuh (snapshot dblp-2026-12-01).\n"
        "*Catatan Audit: CAGR 15–25 SmartAgri (15–24: 15,1%) & HealthTech (15–24: 5,2%) terdampak jeda/perubahan indeksasi DBLP 2025 pada MDPI Remote Sensing, IGARSS, & EMBC.",
        ha="center",
        fontsize=8.2,
        color="#475569",
        style="italic",
    )
    plt.tight_layout(rect=[0.01, 0.068, 0.99, 0.92])
    return _finalize_fig(fig, save_path=save_path, show=show)


def plot_colocation_zoning(
    zoning_df: pd.DataFrame,
    n_all_authors: int,
    save_path: Path | str | None = None,
    show: bool = True,
) -> plt.Figure:
    """Grafik 2: Heatmap Overlap Penulis (%) dan Matriks Lift Co-Location 600 Ha."""
    apply_executive_style()
    order = ["AI_Autonomous", "Robotics_EV_Control", "CyberPhysical_Mfg_Sec", "HealthTech_BioAI", "SmartAgri_EarthObs"]
    short_labels = [CLUSTER_SHORT[c] for c in order]
    n = len(order)
    pct_mat = np.full((n, n), np.nan)
    lift_mat = np.full((n, n), np.nan)

    for _, row in zoning_df.iterrows():
        i, j = order.index(row["from_cluster"]), order.index(row["to_cluster"])
        pct_mat[i, j] = row["pct_from_in_to"]
        lift_mat[i, j] = row["lift"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 6.3))

    cmap1 = plt.cm.Blues.copy()
    cmap1.set_bad(color="#F1F5F9")
    im1 = ax1.imshow(pct_mat, cmap=cmap1, vmin=6, vmax=30)
    ax1.set_xticks(range(n))
    ax1.set_yticks(range(n))
    ax1.set_xticklabels(short_labels, rotation=22, ha="right", fontweight="bold")
    ax1.set_yticklabels(short_labels, fontweight="bold")
    ax1.set_xlabel("Klaster Tujuan (Juga Menerbitkan di Sini)")
    ax1.set_ylabel("Klaster Asal (Populasi Penulis)")
    ax1.set_title("A. Overlap Penulis Lintas-Klaster (% dari Asal)", pad=12, fontweight="bold", color="#0F172A")
    for i in range(n):
        for j in range(n):
            if i == j:
                ax1.text(j, i, "—", ha="center", va="center", color="#94A3B8", fontsize=12)
            else:
                val = pct_mat[i, j]
                ax1.text(j, i, f"{val:.1f}%", ha="center", va="center", color="white" if val >= 20 else "#0F172A", fontsize=10, fontweight="bold")
    plt.colorbar(im1, ax=ax1, fraction=0.046, pad=0.04).set_label("% Penulis Overlap", fontsize=9)

    cmap2 = plt.cm.YlOrRd.copy()
    cmap2.set_bad(color="#F1F5F9")
    im2 = ax2.imshow(lift_mat, cmap=cmap2, vmin=1.0, vmax=4.9)
    ax2.set_xticks(range(n))
    ax2.set_yticks(range(n))
    ax2.set_xticklabels(short_labels, rotation=22, ha="right", fontweight="bold")
    ax2.set_yticklabels(short_labels, fontweight="bold")
    ax2.set_xlabel("Klaster Pasangan")
    ax2.set_title(f"B. Matriks Lift Co-Location (N = {n_all_authors/1e6:.2f} Juta Penulis)", pad=12, fontweight="bold", color="#0F172A")
    for i in range(n):
        for j in range(n):
            if i == j:
                ax2.text(j, i, "—", ha="center", va="center", color="#94A3B8", fontsize=12)
            else:
                val = lift_mat[i, j]
                ax2.text(j, i, f"{val:.2f}x", ha="center", va="center", color="white" if val >= 3.2 else "#0F172A", fontsize=10, fontweight="bold")
    plt.colorbar(im2, ax=ax2, fraction=0.046, pad=0.04).set_label("Lift (>1 = Afinitas Lebih Tinggi dari Acak)", fontsize=9)

    fig.suptitle("Co-Location Zoning Matrix untuk Masterplan 600 Ha Corporate R&D Walini (Full-DBLP 2015–2025 Penuh)", fontsize=13.5, fontweight="bold", color="#0F172A", y=0.975)
    fig.text(
        0.5,
        0.015,
        "Rekomendasi Tata Ruang Hub-and-Spoke Berbasis Bukti: AI & Autonomous sebagai Central Compute Hub; Robotics/EV + Cyber-Physical/Mfg digabung\n"
        "dalam satu Hardware Corridor (Lift 4,67x; 28,5% penulis Robotics juga di AI); HealthTech & SmartAgri sebagai spoke khusus terhubung ke AI Hub.",
        ha="center",
        fontsize=8.5,
        color="#334155",
        style="italic",
    )
    plt.tight_layout(rect=[0.01, 0.075, 0.99, 0.92])
    return _finalize_fig(fig, save_path=save_path, show=show)


def plot_ecosystem_benchmark(
    df_bench: pd.DataFrame,
    save_path: Path | str | None = None,
    show: bool = True,
) -> plt.Figure:
    """Grafik 3: Jurang Kolaborasi Industri–Akademia & Keterbukaan Global (4 Ekosistem)."""
    apply_executive_style()
    order = ["Indonesia_National", "Bandung_Hub_Walini", "ITB_Anchor_Only", "Paris_Saclay_Cluster", "Tsukuba_Science_City", "Silicon_Valley_Core"]
    label_map = {
        "Indonesia_National": "Indonesia\n(Nasional)",
        "Bandung_Hub_Walini": "Bandung Hub\n(ITB+TelU+Unpad)",
        "ITB_Anchor_Only": "ITB\n(Anchor Walini)",
        "Paris_Saclay_Cluster": "Paris-Saclay\n(UPS+IPP+INRIA)",
        "Tsukuba_Science_City": "Tsukuba City\n(UTsukuba+AIST+NIMS)",
        "Silicon_Valley_Core": "Silicon Valley\n(Stanford+Berkeley)",
    }
    df_b = df_bench.set_index("ecosystem").loc[order].reset_index()
    y = np.arange(len(df_b))
    colors_a = ["#94A3B8", "#DC2626", "#EA580C", "#2563EB", "#0D9488", "#1E3A8A"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.4, 6.8), gridspec_kw={"width_ratios": [1.1, 1.0]})

    ax1.barh(y, df_b["industry_collab_pct_15_25"], height=0.54, color=colors_a, alpha=0.92, label="Rasio 2015–2025")
    ax1.scatter(df_b["industry_collab_pct_21_25"], y, color="#0F172A", marker="D", s=34, zorder=5, label="Tren 2021–2025")
    for i, row in df_b.iterrows():
        v, v21, n_comp = row["industry_collab_pct_15_25"], row["industry_collab_pct_21_25"], int(row["with_company_2015_2025"])
        ax1.text(max(v, v21) + 0.45, i, f"{v:.2f}% (21-25: {v21:.2f}% | {n_comp:,} paper)", va="center", ha="left", fontsize=8.2, fontweight="bold" if i in (1, 2, 5) else "normal", color="#991B1B" if i in (1, 2) else "#0F172A")

    ax1.set_yticks(y)
    ax1.set_yticklabels([label_map[e] for e in df_b["ecosystem"]], fontweight="bold", color="#0F172A")
    ax1.set_xlim(0, 35.5)
    ax1.set_xlabel("% Publikasi CS Berkolaborasi dengan Korporasi (type:company)")
    ax1.set_title("A. Jurang Kolaborasi Industri–Akademia (14x–74x Gap)", pad=28, loc="left", color="#0F172A")
    ax1.grid(axis="x", linestyle="--", alpha=0.4, color="#94A3B8")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="lower left", bbox_to_anchor=(0.0, 1.01), ncol=2, frameon=False, fontsize=8.8)

    ax1.annotate(
        "GAP KRITIS WALINI:\n• ITB (0,71%) tertinggal 14,5x dari Paris-Saclay,\n  14,7x dari Tsukuba, & 26,1x dari Silicon Valley.\n• Bandung Hub (0,25%) tertinggal 41x–74x!",
        xy=(15.0, 1.98),
        xytext=(16.5, 1.25),
        fontsize=8.1,
        color="#7F1D1D",
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.42", facecolor="#FEF2F2", edgecolor="#DC2626", linewidth=1.0),
        arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.1, connectionstyle="arc3,rad=0.14"),
    )

    hub_order = ["ITB_Anchor_Only", "Bandung_Hub_Walini", "Tsukuba_Science_City", "Silicon_Valley_Core", "Paris_Saclay_Cluster"]
    df_hub = df_bench.set_index("ecosystem").loc[hub_order].reset_index()
    yh = np.arange(len(df_hub))
    ax2.barh(yh + 0.18, df_hub["intl_collab_pct"], height=0.32, color="#3B82F6", label="Kolaborasi Internasional (%)")
    ax2.barh(yh - 0.18, df_hub["high_impact_pct"], height=0.32, color="#10B981", label="High-Impact >50 Sitasi (%)")
    for i, row in df_hub.iterrows():
        ax2.text(row["intl_collab_pct"] + 0.9, i + 0.18, f"{row['intl_collab_pct']:.1f}%", va="center", ha="left", fontsize=8.5, color="#1D4ED8", fontweight="bold")
        ax2.text(row["high_impact_pct"] + 0.9, i - 0.18, f"{row['high_impact_pct']:.1f}%", va="center", ha="left", fontsize=8.5, color="#047857", fontweight="bold")
        ax2.text(56.0, i, f"Vol: {int(row['cs_papers_2015_2025']):,}", va="center", ha="left", fontsize=8.3, color="#1E293B", fontweight="bold", bbox=dict(boxstyle="round,pad=0.3", facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=0.8))

    ax2.set_yticks(yh)
    ax2.set_yticklabels([label_map[e] for e in df_hub["ecosystem"]], fontweight="bold", color="#0F172A")
    ax2.set_xlim(0, 72)
    ax2.set_xlabel("Persentase dari Total Publikasi CS 2015–2025 (%)")
    ax2.set_title("B. Keterbukaan Global, Sitasi >50, & Volume CS", pad=28, loc="left", color="#0F172A")
    ax2.grid(axis="x", linestyle="--", alpha=0.4, color="#94A3B8")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="lower left", bbox_to_anchor=(0.0, 1.01), ncol=2, frameon=False, fontsize=8.6)

    fig.suptitle("Benchmark 4 Ekosistem Global (OpenAlex CS 2015–2025): Mengapa Walini Butuh Akuisisi Tenant Berbasis Data", fontsize=13.5, fontweight="bold", color="#0F172A", y=0.98)
    fig.text(
        0.5,
        0.015,
        "Sumber: OpenAlex REST API (primary_topic.field.id:fields/17 Computer Science, 2015–2025 penuh, is_retracted:false).\n"
        "Temuan Utama: Volume CS Bandung Hub (12.605) sudah 1,57x Tsukuba (8.025), sehingga bottleneck Walini bukan jumlah paper, melainkan koneksi korporasi & dampak global.",
        ha="center",
        fontsize=8.3,
        color="#475569",
        style="italic",
    )
    plt.tight_layout(rect=[0.01, 0.065, 0.99, 0.92])
    return _finalize_fig(fig, save_path=save_path, show=show)


def _clean_company_label(name: str, cc: str) -> str:
    rep = {
        "Systems, Applications & Products in Data Processing (Germany)": "SAP (DE)",
        "Huawei Technologies (China)": "Huawei (CN)",
        "Alibaba Group (China)": "Alibaba Group (CN)",
        "Alibaba DAMO Academy (China)": "Alibaba DAMO (CN)",
        "Microsoft Research Asia (China)": "MS Research Asia (CN)",
        "Google DeepMind (United Kingdom)": "Google DeepMind (GB)",
        "Pertamina (Indonesia)": "Pertamina (ID)",
        "Amazon (United States)": "Amazon (US)",
        "Samsung (South Korea)": "Samsung (KR)",
        "Capital One (United States)": "Capital One (US)",
        "Ernst & Young (United States)": "Ernst & Young (US)",
        "MathWorks (United States)": "MathWorks (US)",
        "Microsoft (United States)": "Microsoft (US)",
        "Google (United States)": "Google (US)",
        "NTT (Japan)": "NTT (JP)",
        "IBM (United States)": "IBM (US)",
        "Cognizant (United States)": "Cognizant (US)",
        "Cohere (Canada)": "Cohere (CA/US)",
        "Bloomberg (United States)": "Bloomberg (US)",
        "Tencent (China)": "Tencent (CN)",
        "Sensetime (China)": "SenseTime (CN)",
        "ByteDance (China)": "ByteDance (CN)",
        "Salesforce (United States)": "Salesforce (US)",
        "Ant Group (China)": "Ant Group (CN)",
        "Jingdong (China)": "JD.com (CN)",
        "Baidu (China)": "Baidu (CN)",
        "Meta (United States)": "Meta (US)",
    }
    return rep.get(name, f"{name.split('(')[0].strip()} ({cc})")


def plot_warm_anchor_tenants(
    df_warm_id: pd.DataFrame,
    df_warm_asean: pd.DataFrame,
    save_path: Path | str | None = None,
    show: bool = True,
) -> plt.Figure:
    """Grafik 4: Tier-1 Warm Tenants Indonesia vs Tier-2 ASEAN Spillover Pipeline."""
    apply_executive_style()
    df_id_p = df_warm_id.head(15).iloc[::-1].reset_index(drop=True)
    df_as_p = df_warm_asean[~df_warm_asean["company_name"].str.contains("Cayman Islands", na=False)].head(15).iloc[::-1].reset_index(drop=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.4, 7.2))

    y1 = np.arange(len(df_id_p))
    c1 = ["#D97706" if r["is_domestic_id"] else ("#1D4ED8" if r["itb_coauthored_papers_18_25"] > 0 else "#0D9488") for _, r in df_id_p.iterrows()]
    ax1.barh(y1, df_id_p["coauthored_cs_papers_18_25"], height=0.64, color=c1, alpha=0.92)
    ax1.set_yticks(y1)
    ax1.set_yticklabels([_clean_company_label(r["company_name"], r["country_code"]) for _, r in df_id_p.iterrows()], fontweight="bold", fontsize=8.8)
    for i, r in df_id_p.iterrows():
        v, itb_v = int(r["coauthored_cs_papers_18_25"]), int(r["itb_coauthored_papers_18_25"])
        ax1.text(v + 0.35, i, f"{v} (ITB: {itb_v})" if itb_v > 0 else f"{v}", va="center", ha="left", fontsize=8.5, fontweight="bold", color="#0F172A")
    ax1.set_xlim(0, 29.0)
    ax1.set_xlabel("Jumlah Publikasi CS Ko-Autor dengan Indonesia (2018–2025)")
    ax1.set_title("A. Tier-1 Warm Tenants di Indonesia (Total = 200 Paper)", pad=12, loc="left", color="#0F172A")
    ax1.grid(axis="x", linestyle="--", alpha=0.4, color="#94A3B8")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(
        handles=[
            mpatches.Patch(color="#D97706", label="BUMN / Domestik (Anchor Danantara)"),
            mpatches.Patch(color="#1D4ED8", label="MNC Ko-Autor Langsung dgn ITB"),
            mpatches.Patch(color="#0D9488", label="MNC Aktif di RI (Belum Langsung ITB)"),
        ],
        loc="lower right",
        frameon=True,
        facecolor="white",
        edgecolor="#E2E8F0",
        fontsize=8.2,
    )

    y2 = np.arange(len(df_as_p))
    c2 = ["#0D9488" if r["indonesia_coauthored_papers_18_25"] > 0 else "#E11D48" for _, r in df_as_p.iterrows()]
    ax2.barh(y2, df_as_p["coauthored_cs_papers_18_25"], height=0.64, color=c2, alpha=0.90)
    ax2.set_yticks(y2)
    ax2.set_yticklabels([_clean_company_label(r["company_name"], r["country_code"]) for _, r in df_as_p.iterrows()], fontweight="bold", fontsize=8.8)
    for i, r in df_as_p.iterrows():
        v, id_v = int(r["coauthored_cs_papers_18_25"]), int(r["indonesia_coauthored_papers_18_25"])
        ax2.text(v + 9, i, f"{v} (RI: {id_v})" if id_v > 0 else f"{v} (RI: 0)", va="center", ha="left", fontsize=8.4, fontweight="bold", color="#0F766E" if id_v > 0 else "#9F1239")
    ax2.set_xlim(0, 825)
    ax2.set_xlabel("Jumlah Publikasi CS Ko-Autor di ASEAN-5 (ID/SG/MY/TH/VN, 2018–2025)")
    ax2.set_title("B. Tier-2 ASEAN Spillover (RI: 200 / 5.487 = 3,6%)", pad=12, loc="left", color="#0F172A")
    ax2.grid(axis="x", linestyle="--", alpha=0.4, color="#94A3B8")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(
        handles=[
            mpatches.Patch(color="#0D9488", label="Sudah Punya Jejak Ko-Autor di Indonesia"),
            mpatches.Patch(color="#E11D48", label="Aktif di ASEAN, Belum di RI (Conquest Target)"),
        ],
        loc="lower right",
        frameon=True,
        facecolor="white",
        edgecolor="#E2E8F0",
        fontsize=8.2,
    )

    fig.suptitle("Pipeline Akuisisi Anchor Tenant Korporasi Walini (600 Ha R&D): Warm Leads Indonesia vs Spillover ASEAN", fontsize=13.5, fontweight="bold", color="#0F172A", y=0.98)
    fig.text(
        0.5,
        0.014,
        "Sumber: OpenAlex REST API (CS fields/17, 2018–2025, terverifikasi type=company).\n"
        "Catatan Audit DAT: Ko-autorship Capital One/Cohere/Bloomberg dgn ITB digerakkan oleh diaspora ITB (IndoNLP); entitas seperti EY/Cognizant/MathWorks belum terverifikasi di venue tier-1 Full-DBLP.",
        ha="center",
        fontsize=8.2,
        color="#475569",
        style="italic",
    )
    plt.tight_layout(rect=[0.01, 0.068, 0.99, 0.925])
    return _finalize_fig(fig, save_path=save_path, show=show)
