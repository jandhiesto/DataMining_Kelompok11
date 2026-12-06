# Task 0 — Catatan Kesepakatan Data & Filter Bersama (UAS Project 2)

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
* **2025 (Belum Lengkap di Sejumlah Venue Kritis):** Total main-track turun **`-6.0%`** (`189,942` paper) dan jumlah venue anjlok **`-19.09%`** (`1,611` vs `1,991` venue).
  * **Bukti fatal jika memaksa CAGR berhenti di 2025:** **`EMBC 2025 = 0` paper** (padahal `1.386` di 2024), **`IGARSS 2025 = 0` paper** (`2.589` di 2024), dan **`CoRL 2025 = 0` paper** (`264` di 2024). Memakai 2025 sebagai titik akhir CAGR akan membuat klaster *Kesehatan & Bio-AI* tampak **menyusut (`-0,26%`)** padahal sejatinya tumbuh **`+3,69%` (2015–2024)**!
* **2026 (Sangat Parsial — Snapshot 1 Des 2026):** Turun **`-41.15%`** (`111,776` paper di `774` venue; `NeurIPS`, `ICML`, `IROS`, `ICASSP`, `CCS`, `GLOBECOM`, `BIBM` masih `0` di 2026).
* **Aturan:** Seluruh perhitungan **CAGR (`2015–2024`, 9 tahun)**, **retensi (`2015→2016` s.d. `2023→2024`)**, **penulis baru (`2017–2024`)**, **Jaccard tahun terakhir (`2024`)**, dan **greedy maximum coverage (`2024`)** berhenti di **2024**. *(Untuk konferensi yang memang sudah lengkap di 2025 seperti NeurIPS/ICLR/ACL/CVPR, data 2025 boleh ditampilkan sebagai catatan/indikator tambahan terpisah, bukan dicampur ke perbandingan lintas venue atau klaster.)*

### Keputusan B — Perlakuan Workshop & Prefix: **Keluarkan Workshop (`not is_workshop`) & Khusus Konferensi (`in_conf_prefix`)**
* Pada rentang 2015–2025 terdapat `109,593` baris workshop yang terdistribusi tidak merata karena konvensi DBLP berbeda antar-venue (`MICCAI` dan `CVPR` menggabungkan workshop ke `venue_key` induk, sedangkan `ICCV` memisahkannya ke `iccvw`):

| Venue | Klaster Ide D | Total Paper (2015–2025) | Main Track | Workshop | % Workshop |
| :--- | :--- | ---: | ---: | ---: | ---: |
| `miccai` (MICCAI) | Kesehatan & Bio-AI | 11,099 | 6,067 | 5,032 | **45.3%** |
| `sp` (SP) | Siber-Fisik & Keamanan | 1,892 | 1,435 | 457 | **24.1%** |
| `cvpr` (CVPR) | AI & Sistem Otonom | 22,752 | 17,429 | 5,323 | **23.4%** |
| `icc` (ICC) | Siber-Fisik & Keamanan | 14,329 | 11,064 | 3,265 | **22.8%** |
| `globecom` (GLOBECOM) | Siber-Fisik & Keamanan | 14,243 | 11,078 | 3,165 | **22.2%** |
| `ccs` (CCS) | Siber-Fisik & Keamanan | 4,136 | 3,263 | 873 | **21.1%** |
| `eccv` (ECCV) | AI & Sistem Otonom | 8,317 | 6,580 | 1,737 | **20.9%** |
| `ijcai` (IJCAI) | AI & Sistem Otonom | 10,247 | 9,464 | 783 | **7.6%** |

* Membuang `is_workshop=True` dan `in_conf_prefix=False` (`3,161` baris) membuat paket sponsorship *main track* (Ide C) dan perbandingan 4 klaster CS (Ide D) adil tanpa distorsi.

### Keputusan C — Definisi Penulis Unik: **1 `author_id` Dihitung Sekali per `(venue_key, year)`**
* Menggunakan `df.explode("author_id")[["author_id", "venue_key", "year"]].drop_duplicates()`.
* Pada data terfilter **`dblp-2026-12-01` (`2015–2024`, main-track conf):**
  * Total publikasi bersih: **`1,699,808`** paper di **`3,787`** venue unik.
  * Baris hasil `explode`: **`6,587,500`** entri author-paper → **`5,461,649`** tripel unik `(author_id, venue_key, year)` (mengempiskan **`1,125,851`** duplikasi multi-paper = `17.09%`).
  * Total penulis unik global 2015–2024: **`1,637,505`** penulis.

---

## 3. Tiga Catatan Teknis Kritis untuk Task 1 (Rakha) & Task 2 (Rafa)
1. **Venue `acc` (Task 2 — Robotika & Kendali):** Di seluruh arsip `dblp-2026-12-01`, `acc` hanya tercatat pada tahun **`[2007, 2011]`** (`1.303` paper) dan **0 baris pada `2015–2026`**. Catat sebagai *absent in 2015–2024* dan keluarkan dari klaster Robotika & Kendali.
2. **Venue Biennial (`ICCV` & `ECCV`):** `ICCV` berlangsung tiap tahun ganjil (`2021, 2023, 2025`), sedangkan `ECCV` berlangsung tiap tahun genap (`2020, 2022, 2024, 2026`). Pada tahun `2024`, `ECCV` hadir (`2.386` paper) sedangkan `ICCV = 0` (bukan data hilang, melainkan jadwal dua tahunan).
3. **Peringatan Penyebut `Lift` Antarklaster (Task 2):** Gunakan **seluruh penulis unik DBLP terfilter (`N = 1,637,505`)** sebagai semesta transaksi (mis. dengan menambahkan item `"Lainnya"` bagi venue di luar 4 klaster). Jika transaksi hanya memuat penulis di dalam 4 klaster saja, bias penyebut (*conditional universe*) akan membuat semua pasangan klaster memiliki `lift < 1,0` (`0,24–0,46`), padahal terhadap semesta DBLP seluruh pasangan memiliki asosiasi positif kuat (`lift = 1,40–2,75`).
