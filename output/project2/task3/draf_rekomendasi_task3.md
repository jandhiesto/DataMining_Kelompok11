# Task 3 — Perbandingan Insight & Draf Rekomendasi Keputusan (UAS Project 2)

**Penanggung Jawab:** Anggota 3 (Boye Mangaratua Ginting — 13523127)  
**Alternatif Dibandingkan:**
* **Alternatif C:** Konsultasi Sponsorship Konferensi (`RK-01 / BY-02b`)
* **Alternatif D:** InnoZone Intelligence — Modul Klaster Ilmu Komputer (`RF-03`)

**Snapshot Resmi Project 2:** **`dblp-2026-12-01`** (`data/clean_inproceedings_2026_12_01.parquet`, cocok 100% pada potongan 2015–2025 = `2.001.785` baris dengan branch `origin/dblp_2026_12_01`).  
**Status Data:** Baseline seluruh metrik kunci sudah diverifikasi langsung menggunakan filter bersama **Task 0** (`2015 <= year <= 2024 and not is_workshop and in_conf_prefix`). Siap di-sinkronkan dengan angka final Task 1 (Anggota 1) dan Task 2 (Anggota 2) pada pukul 14.00 WIB melalui `inputs_task1_task2.json`.

---

## 1. Rekomendasi Utama (Executive Decision)

> **Rekomendasi: Pilih Alternatif C (Konsultasi Sponsorship Konferensi) sebagai lini bisnis prioritas pertama.**

* **Skor Tertimbang Matriks Keputusan:** **Ide C = `4.00 / 5,00`** vs **Ide D = `2.70 / 5,00`** (unggul **`+1.30` poin**).
* **Expected Value (EV) Revenue:** **Ide C = `$334,500` (~Rp5.35 M)** vs **Ide D = `$216,950` (~Rp3.47 M)** termasuk siklus pembaruan (`$186,250` studi awal saja) — Ide C unggul **`+54.2%`** secara ekspektasi pendapatan meski harga per kontrak Ide D lebih tinggi.
* **Stabilitas Keputusan (Uji Sensitivitas ±10 pp):** **Ide C menang pada `10 dari 10` skenario pergeseran bobot ±10 poin persentase** (`0` perubahan pemenang; margin tersempit tetap **`+1.22` poin**). Bahkan pada *Stress Test 1* (jika skor Revenue Ide D dinaikkan dari 3 menjadi 5 lewat ekspansi ASEAN), Ide C tetap unggul (`4,00` vs `3,20`). Ide D hanya bisa mengungguli Ide C pada skenario ekstrem (*Stress Test 2*: skor Revenue D=5, Pembeli D=4, bobot Revenue melonjak ke 45%, sementara bobot Waktu & Risiko masing-masing ditekan menjadi 5%).

---

## 2. Revenue Driver Tree, 3 Skenario, & Expected Value

*Rumus Ide C:* `Revenue_C = Jumlah Perusahaan Sponsor Sasaran × Tingkat Konversi × Harga Paket Konsultasi`  
*Rumus Ide D:* `Revenue_D = (Jumlah Kawasan Sasaran × Tingkat Konversi × Harga Studi) + (Klien × Rasio Pembaruan × Harga Pembaruan)`  
*Catatan Transparansi:* Seluruh probabilitas skenario disamakan (`25% / 50% / 25%`) agar perbandingan netral. Angka tarif sponsor (`SRC-01..05`), jumlah KEK/STP (`SRC-09..10`), dan *billing rate* INKINDO (`SRC-07`) berasal dari **sumber publik terverifikasi**; seluruh angka konversi, jangkauan *outreach*, dan harga paket jasa yang belum memiliki harga pasar baku diberi label eksplisit **`ASUMSI`**.

| Alternatif | Skenario (Prob.) | Target Pasar | Konversi *(ASUMSI)* | Klien | Harga Awal *(ASUMSI terkalibrasi)* | Pembaruan *(ASUMSI)* | Total Revenue (USD) | Ekuivalen (Rp Miliar) | Kontribusi EV (USD) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Ide C** | Konservatif (25%) | 120 perusahaan | 5,0% | 6,0 | $8.000 | $0 | $48.000 | Rp0,77 M | $12.000 |
| **Ide C** | Moderat (50%) | 200 perusahaan | 10,0% | 20,0 | $12.000 | $0 | $240.000 | Rp3,84 M | $120.000 |
| **Ide C** | Optimis (25%) | 300 perusahaan | 15,0% | 45,0 | $18.000 | $0 | $810.000 | Rp12,96 M | $202.500 |
| **Ide C** | **Expected Value** | — | — | — | — | — | — | **Rp5.35 M** | **$334,500** |
| **Ide D** | Konservatif (25%) | 10 kawasan | 10,0% | 1,0 | $25.000 | $4.000 (50% × $8k) | $29.000 | Rp0,46 M | $7.250 |
| **Ide D** | Moderat (50%) | 25 kawasan | 12,0% | 3,0 | $45.000 | $21.600 (60% × $12k) | $156.600 | Rp2,51 M | $78.300 |
| **Ide D** | Optimis (25%) | 40 kawasan | 15,0% | 6,0 | $75.000 | $75.600 (70% × $18k) | $525.600 | Rp8,41 M | $131.400 |
| **Ide D** | **Expected Value** | — | — | — | — | — | — | **Rp3.47 M** | **$216,950** |

**Wawasan Kunci Bisnis (*Trade-off* Utama):**
* **Ide D** menawarkan nilai kontrak per klien hampir **4× lebih besar** (`$45.000` vs `$12.000` di skenario moderat), sehingga sangat memikat secara *headline deal size*.
* Namun **Ide C** mengalahkan Ide D secara **Expected Value (`+54,2%`)** dan jauh lebih sehat secara profil risiko: 1 konferensi CS besar saja memiliki `33–34+` sponsor korporat berbayar (`SRC-05`), tarif sponsor naik `+25%–33%` dalam setahun (`ACL 2025 -> 2026`, `SRC-01/02`), dan menghindari 1 saja paket Gold/Platinum yang tumpang-tindih (`$15.000–$65.000`, `SRC-01..04`) langsung menutup biaya jasa konsultasi (`$12.000`) lebih dari **100% ROI** di tahun pertama.

---

## 3. Matriks Keputusan Tertimbang

| Kode | Kriteria | Bobot | Skor C | Tertimbang C | Skor D | Tertimbang D | Selisih (C − D) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| K1 | Potensi Revenue (Expected Value) | 25% | 4 | **1.00** | 3 | **0.75** | +0.25 |
| K2 | Kejelasan Pembeli & Akses Pasar | 20% | 4 | **0.80** | 3 | **0.60** | +0.20 |
| K3 | Kekuatan Bukti Data (Langsung dari DBLP) | 25% | 4 | **1.00** | 3 | **0.75** | +0.25 |
| K4 | Waktu Menuju Revenue (Time-to-Revenue) | 15% | 4 | **0.60** | 2 | **0.30** | +0.30 |
| K5 | Profil Risiko (Skor Tinggi = Risiko Lebih Rendah) | 15% | 4 | **0.60** | 2 | **0.30** | +0.30 |
| **TOTAL** | **Skor Tertimbang Total (Skala 1–5)** | **100%** | — | **4.00** | — | **2.70** | **+1.30** |

*(Rubrik rinci 1–5 dan pelacakan bukti lengkap tersedia pada `scoring_rubric.csv`, `decision_matrix.csv`, dan Sheet 2 & 4 di `Task3_Decision_Analysis_Kelompok11.xlsx`.)*

---

## 4. Hasil Uji Sensitivitas (±10 Poin Persentase per Bobot)

| Skenario Uji | Skor C | Skor D | Margin (C − D) | Pemenang | Berubah? |
| :--- | ---: | ---: | ---: | :--- | :--- |
| Base Case (Bobot Awal) | 4.00 | 2.70 | +1.30 | **Ide C** | Tidak |
| K1 (+10 pp): Potensi Revenue (Expected Value) | 4.00 | 2.74 | +1.26 | **Ide C** | Tidak |
| K1 (-10 pp): Potensi Revenue (Expected Value) | 4.00 | 2.66 | +1.34 | **Ide C** | Tidak |
| K2 (+10 pp): Kejelasan Pembeli & Akses Pasar | 4.00 | 2.74 | +1.26 | **Ide C** | Tidak |
| K2 (-10 pp): Kejelasan Pembeli & Akses Pasar | 4.00 | 2.66 | +1.34 | **Ide C** | Tidak |
| K3 (+10 pp): Kekuatan Bukti Data (Langsung dari DBLP) | 4.00 | 2.74 | +1.26 | **Ide C** | Tidak |
| K3 (-10 pp): Kekuatan Bukti Data (Langsung dari DBLP) | 4.00 | 2.66 | +1.34 | **Ide C** | Tidak |
| K4 (+10 pp): Waktu Menuju Revenue (Time-to-Revenue) | 4.00 | 2.62 | +1.38 | **Ide C** | Tidak |
| K4 (-10 pp): Waktu Menuju Revenue (Time-to-Revenue) | 4.00 | 2.78 | +1.22 | **Ide C** | Tidak |
| K5 (+10 pp): Profil Risiko (Skor Tinggi = Risiko Lebih Rendah) | 4.00 | 2.62 | +1.38 | **Ide C** | Tidak |
| K5 (-10 pp): Profil Risiko (Skor Tinggi = Risiko Lebih Rendah) | 4.00 | 2.78 | +1.22 | **Ide C** | Tidak |
| Stress Test 1: Ide D skala ASEAN (Skor K1_D naik 3->5, bobot base) | 4.00 | 3.20 | +0.80 | **Ide C** | Tidak |
| Stress Test 2: Ekstrem Pro-D (K1_D=5, K2_D=4, w_K1=45%, w_K4/K5=5%) | 4.00 | 4.05 | -0.05 | **Ide D** | Ya |

**Kesimpulan Sensitivitas:** Keputusan memilih **Ide C** tidak sensitif terhadap pergeseran preferensi manajemen dalam rentang `±10 pp` pada kriteria mana pun (`0/10` perubahan pemenang).

---

## 5. Ringkasan Verifikasi Silang Langsung dari `dblp-2026-12-01` (Filter Task 0)

Verifikasi independen dijalankan pada **`1,699,808`** publikasi konferensi utama (`2015–2024`, tanpa workshop, **`1,637,505`** penulis unik):
* **Bukti Kunci Ide C (Optimasi Jangkauan & Redundansi Sponsor 2024):**
  * **Greedy Maximum Coverage vs Naive Top-k (Top 30 konferensi 2024):**
    * `k = 3`: Naive Top-3 (`nips, aaai, cvpr`) menjangkau `34,244` penulis unik, sedangkan kombinasi optimal Greedy (`nips, igarss, aaai`) menjangkau `35,901` penulis unik (**`+4.84%`** / `+1,657` penulis tambahan).
    * `k = 5`: Naive Top-5 (`46,790`) vs Greedy (`nips, igarss, aaai, icassp, emnlp` = `50,321`, **`+7.55%`** / **`+3,531` penulis unik tambahan** dengan jumlah slot sponsor sama).
  * **Irisan Audiens Nyata (2024):** `ICLR & NeurIPS` beririsan `3,493` penulis unik (`37.8%` penulis ICLR juga publikasi di NeurIPS pada tahun yang sama; Jaccard `0.1433`); `CVPR & ECCV` beririsan `3,189` penulis (Jaccard `0.1842`); `ACL & EMNLP` beririsan `2,673` penulis (Jaccard `0.1777`).
* **Bukti Kunci Ide D (4 Klaster CS 2015–2024):**
  * **Fase 1:** *AI & Sistem Otonom* tumbuh **`+22.07%` CAGR** (`3,785 -> 22,781` paper; pangsa DBLP melonjak `2.5% -> 11.3%`; `127,942` penulis unik).
  * **Fase 2:** *Robotika & Kendali* (`+4.36%` CAGR; catatan: `acc` hanya ada pada 2007 & 2011 dan 0 baris di 2015–2026) & *Kesehatan & Bio-AI* (`+3.69%` CAGR).
  * **Pertahankan:** *Siber-Fisik & Keamanan* (`+2.20%` CAGR; pangsa `1.9% -> 1.7%`).
  * **Sinergi Lintas Klaster:** Pasangan tertinggi `AI & Sistem Otonom <-> Robotika & Kendali` (`13,457` penulis bersama; **Lift `2.69`** terhadap semesta penulis DBLP).

---

## 6. Risiko Utama, Batasan Jujur, & Strategi Mitigasi

### Risiko & Batasan Ide C (Pilihan Utama)
1. **Penulis ≠ Peserta Konferensi (Proksi Tidak Langsung):** Tidak semua penulis hadir fisik, dan banyak peserta industri hadir tanpa menulis paper (contoh: NeurIPS 2024 mencatat `19.756` peserta vs `4.494` paper, rasio `~4,4×`, `SRC-06`). **Mitigasi:** Posisikan DBLP sebagai proksi *active research talent reach* (target utama tim rekrutmen AI & DevRel) dan kombinasikan dengan data jumlah peserta publik konferensi.
2. **Homonim Penulis di DBLP:** Nama umum dapat sedikit menggeser hitungan penulis unik dan retensi. **Mitigasi:** Laporkan sensitivitas dan pertahankan sufiks disambiguasi DBLP (`0001`, `0002`) sebagaimana dilakukan pada preprocessing Tubes 1.
3. **Risiko Replikasi / Komoditisasi:** Karena DBLP terbuka, klien besar bisa mencoba membangun skrip internal. **Mitigasi:** Jual kecepatan eksekusi + kurasi benchmark harga sponsorship lintas konferensi + layanan *refresh* tahunan sebelum siklus anggaran Q1.

### Risiko & Batasan Ide D (Opsi Sekunder — Alasan Tidak Dipilih sebagai Langkah Pertama)
1. **Celah Cakupan Domain & Geografi:** DBLP hanya mencakup ilmu komputer dan tidak memuat afiliasi institusi/negara; tren riset CS global tidak otomatis mencerminkan kesiapan talenta atau permintaan industri lokal Indonesia (Bandung/Walini).
2. **Kesalahan Interpretasi Spasial:** Lift tinggi antarklaster publikasi (`2,74`) menunjukkan tumpang-tindih komunitas riset global, **bukan** bukti langsung bahwa dua gedung laboratorium harus dibangun bersebelahan secara fisik.
3. **Risiko Pengadaan Publik & Konsentrasi Klien:** Siklus tender KEK/STP/BUMN lambat (`6–18 bulan`) dan jadwal proyek strategis dapat bergeser (seperti target groundbreaking Walini yang bergeser ke Maret 2027, `SRC-11`). Ide D lebih cocok dijadikan **produk ekspansi Fase 2** atau **modul sub-kontrak** bersama konsultan masterplan multi-sektor yang diperkaya data afiliasi OpenAlex.

---

## 7. Daftar Sumber Harga Publik & Data Eksternal Terverifikasi

| ID | Relevan | Item | Angka / Fakta Publik | Sumber |
| :--- | :--- | :--- | :--- | :--- |
| SRC-01 | Ide C | Paket Sponsorship ACL / EMNLP 2025 | Diamond $40.000; Platinum $27.500; Gold $15.000; Silver $9.000; Bronze $4.500 | [Tautan](https://2025.emnlp.org/assets/Sponsorship%20brochure%20for%20ACL%202025%20conferences.pdf) |
| SRC-02 | Ide C | Paket Sponsorship ACL 2026 (kenaikan tarif tahunan) | Diamond $50.000 (+25%); Platinum $35.000 (+27%); Gold $20.000 (+33%); Silver $12.000 (+33%) | [Tautan](https://2026.aaclnet.org/assets/Sponsorship%20brochure%20for%20ACL%202026%20Conferences%20-%202026-03-30.pdf) |
| SRC-03 | Ide C | Paket Sponsorship AAAI (AAAI-25 / AAAI-27) | Emerald $100.000; Diamond $50.000–$60.000; Platinum $30.000; Gold $20.000; Silver $10.000 | [Tautan](https://aaai.org/conference/aaai/aaai-27/become-a-sponsor/) |
| SRC-04 | Ide C | Paket Kemitraan IEEE ICRA 2026 (Robotika) | Platinum Partner $65.000; Gold Partner $50.000 | [Tautan](https://2026.ieee-icra.org/partners/partnership-levels-and-opportunities/) |
| SRC-05 | Ide C | Jumlah Sponsor Korporat Aktif di CVPR 2024 & ACL 2025 | CVPR 2024: 34 sponsor Platinum–Silver (15 Platinum, 17 Gold, 2 Silver); ACL 2025: 33 sponsor korporat (9 Diamond, 10 Platinum, 3 Gold, 3 Silver, 7 Bronze, 1 Partner) | [Tautan](https://cvpr.thecvf.com/Conferences/2024/Sponsors?embed=true) |
| SRC-06 | Ide C | Peserta Resmi NeurIPS 2024 & CVPR 2024 | NeurIPS 2024: 19.756 total (16.777 in-person + 2.978 virtual); CVPR 2024: >12.000 peserta dari 76 negara | [Tautan](https://media.neurips.cc/Conferences/NeurIPS2024/NeurIPS2024-Fact_Sheet.pdf) |
| SRC-07 | Ide D | Pedoman Standar Minimal Billing Rate Tenaga Ahli INKINDO 2024–2025 | Ahli Muda S1 Rp27,3–30+ jt/bln; S2 Rp35,6–39+ jt/bln; S3 Rp45,9+ jt/bln; Ahli Madya/Utama Rp40–100+ jt/bln (Indeks DKI 1,000) | [Tautan](https://www.inkindo-dki.org/download-regulasi/pedoman-standar-minimal-tahun-2025) |
| SRC-08 | Ide D | Benchmark Internasional Hibah Studi Kelayakan Research & Innovation Park (U.S. EDA / UTSA) | Skala penuh studi kelayakan multi-sektor ~ $250.000–$350.000 | [Tautan](https://news.utsa.edu/2020/07/utsa-to-launch-feasibility-study-of-research-and-innovation-park/) |
| SRC-09 | Ide D | Jumlah Kawasan Ekonomi Khusus (KEK) Resmi di Indonesia | 25 KEK resmi (termasuk KEK Digital/Teknologi seperti KEK Nongsa 166,45 ha & KEK Singhasari 120,3 ha) | [Tautan](https://kek.go.id/id/media/press/kolaborasi-kek-bps-dan-hki-data-jadi-kunci-pertumbuhan-ekonomi) |
| SRC-10 | Ide D | Jaringan Science Techno Park (STP) PTNBH & Nasional Indonesia | 4 STP PTNBH utama (UI, ITB, IPB, UGM) sebagai hub inovasi nasional + jaringan STP daerah/kampus (ITS, Telkom/BTP, Solo, Cimahi, Puspiptek, BRIN) | [Tautan](https://kemdiktisaintek.go.id/news/article/pengembangan-stp-perguruan-tinggi-indonesia-semakin-diperkuat) |
| SRC-11 | Ide D (Audit Klaim) | Jadwal Groundbreaking Smart City Walini & Subang | Target Presiden Prabowo: Maret 2027 (menggeser target awal internal Danantara Januari 2027) | [Tautan](https://katadata.co.id/berita/industri/6b10fbe4b8e12/indonesia-akan-groundbreaking-smart-city-di-subang-dan-walini-pada-maret-2027) |
| SRC-12 | Audit Klaim | Verifikasi Jurnal Lev & Sougiannis (1996) | Journal of Accounting and Economics, Vol. 21, Issue 1, pp. 107–138 (BUKAN JFQA) | [Tautan](https://doi.org/10.1016/0165-4101(95)00410-6) |

---

## 8. Audit Lengkap "Klaim yang Perlu Dicek" (dari `Ideasi.docx`)

| Klaim | Status Audit | Temuan & Bukti |
| :--- | :--- | :--- |
| Lift ECOC -> OFC = 81,81 | **TERVERIFIKASI (Tubes 1)** | Tubes 1 (2025-12-01): lift = 81,81, conf = 71,29% (output/role2/task5_association_rules.csv). Pada branch 2026-12-01: lift = 80,25, conf = 66,49%. |
| Lift CoRL -> ICRA = 35,56 | **TERVERIFIKASI (Tubes 1)** | Tubes 1 (2025-12-01): lift = 35,56, conf = 58,33%. Pada branch 2026-12-01: lift = 37,16, conf = 58,15%. |
| ICCV -> CVPR = 69,5% & ECCV -> CVPR = 58,7% | **TERVERIFIKASI (Tubes 1) / TERKOREKSI DI FILTER TASK 0** | Tubes 1 full: 69,51% & 58,69% (cocok). Setelah filter Task 0 (2015–2024 tanpa workshop): 61,57% & 56,10%. Catatan: confidence berarti pernah publikasi di keduanya dalam rentang tahun, bukan hadir/loyal. |
| Irisan ICLR–NeurIPS = 15.503 penulis | **TERVERIFIKASI (Tubes 1) / TERKOREKSI DI FILTER TASK 0** | Tubes 1 full (2015–2025 incl. ws): tepat 15.503 penulis (Jaccard 0,2640). Setelah filter Task 0 (2015–2024 main track): 11.541 penulis (khusus 2024: 3.500 penulis, Jaccard 0,1439). |
| CVPR = 5,23 penulis/paper | **TERVERIFIKASI (Tubes 1)** | Tubes 1 full: tepat 5,23 penulis/paper (task2_all_venues_popularity.csv). Setelah filter Task 0 (tanpa workshop): 4,93 penulis/paper. |
| 485.151 transaksi >=3 venue; penulis maks 92 / 341 venue | **TERVERIFIKASI (Tubes 1) + PERINGATAN HOMONIM** | Tepat cocok dengan task3_transaction_stats.csv (485.151 = Author-Year >=3 venue; 92 = maks Author-Year; 341 = maks Author-Based). Peringatan: angka ekstrem 92/341 sangat dipengaruhi homonim DBLP. |
| Harga paket sponsorship konferensi CS ($50k–$250k) | **TERVERIFIKASI SEBAGIAN & DIPERBARUI** | Tarif resmi publik: ACL 2025 $4,5k–$40k; ACL 2026 $12k–$50k; AAAI $10k–$100k; IEEE ICRA 2026 Gold $50k / Platinum $65k (SRC-01 s.d. SRC-04). Kisaran $250k tidak ditemukan di brosur publik terbuka. |
| Tarif studi konsultasi kawasan inovasi / STP | **TERVERIFIKASI VIA BENCHMARK RESMI** | INKINDO 2025: billing rate tenaga ahli Rp27,3–100+ jt/bln (tim 4–5 ahli x 3–4 bln ~ Rp450 jt–Rp1,2 M / $28k–$75k); hibah studi kelayakan penuh U.S. EDA/UTSA ~$250k–$350k (SRC-07, SRC-08). |
| Walini: groundbreaking Januari 2027, 350–400 ha + 600 ha R&D | **DIKOREKSI (GROUND-BREAKING MARET 2027)** | Katadata (Des 2026, SRC-11): Presiden Prabowo menetapkan target groundbreaking Maret 2027 (menggeser target internal awal Januari 2027). Pembagian rinci 350–400 ha + 600 ha R&D tidak dipakai sebagai klaim utama. |
| Peserta NeurIPS 2024 (16.777 fisik) & CVPR 2024 (>12.000) | **TERVERIFIKASI RESMI** | NeurIPS 2024 Fact Sheet (SRC-06): 19.756 total (16.777 in-person + 2.978 virtual). CVPR 2024 Wrap Release: >12.000 peserta dari 76 negara. |
| Lev & Sougiannis (1996) terbit di JFQA | **DIKOREKSI (SALAH JURNAL)** | Terbit di Journal of Accounting and Economics, Vol. 21, Issue 1, pp. 107–138 (DOI: 10.1016/0165-4101(95)00410-6, SRC-12) — BUKAN JFQA. |
| Jeda waktu 1–3 thn / GPU 4–8 minggu / saham 6–18 bln / keamanan 6–18 bln | **DITOLAK / TIDAK DIPAKAI** | Tidak didukung bukti primer (bahkan klaim keamanan bertentangan dengan bukti Spectre/Meltdown). Tidak digunakan pada Alternatif C maupun D. |
