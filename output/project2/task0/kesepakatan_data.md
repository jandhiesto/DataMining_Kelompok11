# Task 0 — Catatan Kesepakatan Data & Filter Bersama (UAS Project 2)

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
  - Pada `data/clean_inproceedings.parquet` (Tubes 1, `dblp-2025-12-01`): paper 2025 anjlok **-48.83%** (`106,249` paper di `914` venue vs `207,629` paper di `2,164` venue pada 2024 — kehilangan **-57.76%** venue).
  - Bahkan pada snapshot terbaru `dblp-2026-12-01` (branch `dblp_2026_12_01`), paper 2025 masih turun **-6.29%** (`200,414` vs `213,871` di 2024) dan jumlah venue terindeks turun **-20.32%** (`1,816` vs `2,279` venue). Artinya, **berhenti di 2024 adalah keputusan aman di kedua snapshot**.
* **Aturan:** Seluruh perhitungan **CAGR (2015–2024, 9 periode)**, **retensi (`2015→2016` s.d. `2023→2024`)**, **penulis baru (`2017–2024`)**, **Jaccard tahun terakhir (`2024`)**, dan **greedy maximum coverage (`2024`)** berhenti di **2024**.

### Keputusan B — Perlakuan Workshop & Prefix: **Keluarkan Workshop (`not is_workshop`) & Khusus Konferensi (`in_conf_prefix`)**
* **Bukti distorsi jika workshop dibiarkan tercampur:**
  - Terdapat `103,683` baris workshop (`5,46%` dari dataset) yang terdistribusi **tidak merata** karena konvensi DBLP tidak seragam: `CVPR` dan `MICCAI` menggabungkan ribuan paper workshop ke dalam `venue_key` induk, sedangkan `ICCV` memisahkannya ke `venue_key='iccvw'`.
  - Contoh distorsi pada venue inti Ide C & Ide D:

| Venue | Klaster Ide D | Total Paper | Main Track | Workshop | % Workshop |
| :--- | :--- | ---: | ---: | ---: | ---: |
| `miccai` (MICCAI) | Kesehatan & Bio-AI | 10,586 | 6,031 | 4,555 | **43.0%** |
| `sp` (SP) | Siber-Fisik & Keamanan | 1,891 | 1,434 | 457 | **24.2%** |
| `cvpr` (CVPR) | AI & Sistem Otonom | 22,741 | 17,429 | 5,312 | **23.4%** |
| `icc` (ICC) | Siber-Fisik & Keamanan | 14,329 | 11,064 | 3,265 | **22.8%** |
| `globecom` (GLOBECOM) | Siber-Fisik & Keamanan | 12,774 | 10,004 | 2,770 | **21.7%** |
| `ccs` (CCS) | Siber-Fisik & Keamanan | 4,136 | 3,263 | 873 | **21.1%** |
| `eccv` (ECCV) | AI & Sistem Otonom | 8,317 | 6,580 | 1,737 | **20.9%** |
| `ijcai` (IJCAI) | AI & Sistem Otonom | 10,239 | 9,464 | 775 | **7.6%** |

* **Alasan bisnis:**
  - **Ide C:** Paket sponsorship utama (*Platinum/Gold/Silver*) dijual pada konferensi induk (*main track*), bukan workshop terpisah.
  - **Ide D:** Membuang `is_workshop=True` membuat perbandingan volume & CAGR antar-4 klaster CS adil (mencegah klaster Kesehatan/Bio-AI dan Siber-Fisik terdistorsi oleh `MICCAI 43,0%`, `SP 24,2%`, `ICC 22,8%`, `CCS 21,1%`).
  - Memfilter `in_conf_prefix` membuang `2,950` record (`0,15%`) ber-prefix `journals/` atau `series/` yang tidak berasal dari `conf/`.

### Keputusan C — Definisi Penulis Unik: **1 `author_id` Dihitung Sekali per `(venue_key, year)`**
* Menggunakan `df.explode("author_id")[["author_id", "venue_key", "year"]].drop_duplicates()`.
* Pada data terfilter (`1,691,953` publikasi, `3,758` venue unik):
  - Baris hasil `explode`: **`6,557,847`** entri author-paper.
  - Setelah `drop_duplicates()`: **`5,436,289`** tripel unik `(author_id, venue_key, year)` — mengempiskan **`1,121,558`** duplikasi penulis multi-paper di venue & tahun yang sama (`17.1%`).
  - Total penulis unik global 2015–2024: **`1,621,838`** penulis.

---

## 3. Catatan Tambahan Penting untuk Task 1 & Task 2
1. **Untuk Task 2 (Anggota 2 — Pemetaan Klaster):** Venue contoh `acc` (*American Control Conference*) **tidak ada** di `clean_inproceedings.parquet` (terverifikasi 0 baris). Sesuai rencana tugas, catat `acc` sebagai *absent in DBLP `clean_inproceedings`* dan keluarkan dari pemetaan klaster Robotika & Kendali.
2. **Peringatan Metodologi Lift Antarklaster (Sangat Penting untuk Task 2):** Saat membangun transaksi `1 penulis = klaster` untuk menghitung `lift` antarklaster, gunakan **seluruh penulis unik DBLP terfilter (`N = 1,621,838`)** sebagai semesta transaksi (mis. dengan memasukkan bucket `"Lainnya"` bagi venue di luar 4 klaster). Jika transaksi hanya dibatasi pada penulis di dalam 4 klaster saja (`N = 274.631`), akan terjadi bias penyebut (*conditional universe*) yang membuat seluruh pasangan klaster tampak memiliki `lift < 1,0` (`0,24–0,46`), padahal terhadap semesta DBLP seluruh pasangan memiliki asosiasi positif (`lift = 1,39–2,74`, tertinggi `AI & Sistem Otonom <-> Robotika & Kendali = 2,74`).
3. **Keseragaman Snapshot:** Pastikan seluruh anggota menyepakati apakah `clean_inproceedings.parquet` final memakai versi Tubes 1 (`dblp-2025-12-01`) atau versi baru (`dblp-2026-12-01` di branch Rakha) sebelum mengunci angka final pukul 14.00. Filter 1 baris di atas berlaku identik untuk keduanya.
