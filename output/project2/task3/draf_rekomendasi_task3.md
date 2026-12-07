# Task 3 — Perbandingan Insight & Rekomendasi Keputusan Final (UAS Project 2)

**Penanggung Jawab:** Anggota 3 (Boye Mangaratua Ginting — 13523127)  
**Snapshot Resmi Kelompok:** **`dblp-2026-12-01`** (`2015–2025`, tersinkronisasi 100% dengan branch `project2/UAS`)  
**Alternatif Dibandingkan:**
* **Alternatif C (Task 1 — Rakha):** Konsultasi Sponsorship Konferensi (`RK-01 / BY-02b`, sumber: `output/project2/task1/*`)
* **Alternatif D (Task 2 — Rafa):** *ClusterMap Advisory* — Studi Kasus Walini Science & Innovation City (`RF-03`, sumber: `notebooks/clustermap_walini_2015_2025.ipynb`, Full-DBLP `4,74 jt` record + OpenAlex live API)

---

## 1. Rekomendasi Keputusan Eksekutif (Strategi Sekuensial Berbasis Risiko)

> **Rekomendasi Utama (Fase 1 / Bulan 1–6):** **Pilih Alternatif C (Konsultasi Sponsorship Konferensi)** sebagai produk komersial pertama untuk menghasilkan arus kas cepat dengan risiko terkendali.  
> **Opsi Portofolio (Fase 2 / Validasi Bertahap):** **Alternatif D (*ClusterMap Advisory*) tidak dibuang** — karena bukti analitik Full-DBLP + OpenAlex dari Task 2 sangat kuat — melainkan diinkubasi melalui ***paid diagnostic sprint* 6–8 minggu** dengan 1–2 pengelola KEK/STP setelah arus kas Ide C berjalan, dengan syarat anonimisasi/opt-in pada *Bridge Scientists* dan perluasan klaster non-CS.

### Ringkasan Bukti Kuantitatif Utama
* **Skor Tertimbang Matriks Keputusan:** **Ide C = `4.00 / 5,00`** vs **Ide D = `3.20 / 5,00`** (margin **`+0.80` poin** — perbandingan adil: keduanya meraih skor `4/5` pada *Potensi Revenue* dan `4/5` pada *Kekuatan Bukti Data*, sedangkan pembeda tegas ada pada *Kejelasan Pembeli*, *Waktu Menuju Revenue*, dan *Profil Risiko*).
* **Expected Value (EV) Revenue:** **Ide C = `$334,500` (~Rp5.35 M)** vs **Ide D = `$255,350` (~Rp4.09 M)** termasuk siklus pembaruan (`$217,500` studi awal saja) — Ide C unggul **`+31.0%`** secara EV agregat, sementara Ide D unggul **`4,6×`** pada ukuran kontrak satuan (`$55k` vs `$12k` di skenario moderat).
* **Stabilitas Uji Sensitivitas (`±10 pp`):** **Ide C menang pada `10 / 10` skenario pergeseran bobot** (`0` perubahan pemenang; margin tersempit tetap **`+0.66` poin**). Bahkan jika Ide D mencapai skala ASEAN + melengkapi data non-CS (`Stress Test 1`: `K1_D=5, K3_D=5`), Ide C tetap unggul (`4,00` vs `3,70`). **Switching point** bagi Ide D baru tercapai pada `Stress Test 2` (`4,25` vs `4,00`) jika pimpinan memberi bobot `70%` pada Revenue+Data (`40%+30%`) dan menekan bobot Waktu & Risiko masing-masing menjadi `7,5%`.

---

## 2. Sintesis Temuan Final Task 1 & Task 2 (Tersinkronisasi & Terverifikasi `diff = 0`)

### A. Bukti Empiris Alternatif C (dari `output/project2/task1/*`)
* **Skala & Segmentasi 30 Kandidat (`2015–2025`, `1.889.750` paper, `1.773.280` penulis unik):**
  * **Kelompok 1 (*Tumbuh cepat, penulis loyal*):** `9` konferensi utama (`NeurIPS, ICLR, ICCV, EMNLP, ACL, ICML, CVPR, ACM MM, MICCAI`) menjangkau **`81.561` penulis unik 2025** tanpa dobel; rata-rata retensi `26,5%–38,0%`.
  * **Efek ukuran vs loyalitas murni:** Korelasi Spearman ukuran vs retensi = **`0,45`**; setelah mengontrol ukuran, konferensi dengan retensi organik tertinggi di atas ekspektasi ukurannya adalah **CVPR (`+8,5 pp`)**, **ACL (`+3,0 pp`)**, dan **EMNLP (`+2,3 pp`)**.
* **Optimasi Jangkauan Unik (`2025`, dibuktikan *exhaustive optimal*):**
  * **Paket 3 konferensi optimal (`NeurIPS, EMNLP, ICCV`):** menjangkau **`47.499`** penulis unik vs 3 konferensi terbesar (`NeurIPS, ICLR, AAAI` = `45.044`) → tambahan **`+5,45%` (`+2.455` penulis unik)** dengan jumlah slot sponsor sama.
  * **Paket 5 konferensi optimal (`NeurIPS, EMNLP, ICCV, ICASSP, AAAI`):** **`64.461`** vs `63.758` (**`+1,10%` / `+703` penulis**).
* **Bukti Redundansi Sponsor (`2025`, `N = 413.032` penulis unik 2025):**
  * `ACL & EMNLP`: `4.463` penulis tumpang-tindih (**Jaccard `0,1822`**, Lift `8,80`).
  * `CVPR & ICCV`: `4.171` penulis tumpang-tindih (**Jaccard `0,1737`**, Lift `8,74`).
  * `ICLR & NeurIPS`: `5.717` penulis tumpang-tindih (**Jaccard `0,1631`**, `36,5%` penulis ICLR juga publikasi di NeurIPS pada 2025; lintas 2015–2025 terfilter: `17.503` penulis).
* **Nilai Ekonomi Nyata bagi Klien:** Tarif sponsor publik resmi naik `+25%–33%` dalam 1 tahun (`ACL 2025 -> 2026`: Gold `$15k -> $20k`, Platinum `$27,5k -> $35k`, Diamond `$40k -> $50k`; AAAI hingga `$100k`; IEEE ICRA Gold `$50k` / Platinum `$65k`, `SRC-01..04`). Menghindari 1 saja paket Gold/Platinum yang tumpang-tindih langsung menutup biaya jasa konsultasi (`$12.000`) lebih dari **100% ROI**.

### B. Bukti Empiris Alternatif D (dari `notebooks/clustermap_walini_2015_2025.ipynb`)
* **Analisis Full-DBLP (`4.736.937` record `2015–2025`):** Menggabungkan `clean_inproceedings` (`2.001.785`), jurnal formal (`1.920.218`), preprint `CoRR` (`770.313`), `data` (`22.241`), dan `proceedings` (`22.380`).
  * **5 Klaster Digital Walini:** `AI_Autonomous` (`204.593` paper, CAGR 15–25 **`+19,63%`**, lonjakan CoRR **`11,32×`**) sebagai *Central Compute Hub*; `CyberPhysical_Mfg_Sec` (`115.737`, CAGR `+8,40%`, `IEEE IoT Journal +6.434%`); `Robotics_EV_Control` (`107.510`, CAGR `+8,02%`); `HealthTech_BioAI` (`93.666`, CAGR `+4,37%` / 15–24 `+5,23%`); `SmartAgri_EarthObs` (`92.885`, CAGR `+5,76%` / 15–24 `+15,10%` akibat `IGARSS 2025 = 0`).
  * **Co-Location Zoning Matrix (populasi penuh `2.911.693` penulis):** Pasangan terkuat `Robotics_EV_Control ↔ CyberPhysical_Mfg_Sec` (**Lift `4,67×`**, `36.981` penulis bersama, Jaccard `13,82%`) → rekomendasi *Hardware Corridor* bersebelahan; diikuti `Robotics ↔ AI` (**Lift `3,30×`**, `40.389` penulis) dan `CyberPhysical ↔ AI` (**Lift `2,73×`**).
* **Bukti Kesenjangan Ekosistem & Pipeline Tenant (OpenAlex CS Live API):**
  * **Gap Kolaborasi Industri 14×–74×:** Volume CS `Bandung_Hub_Walini` (`12.605` paper) sudah `1,57×` lebih besar dari `Tsukuba Science City` (`8.025`), tetapi rasio ko-autorship industri ITB (`0,71%`) dan Bandung Hub (`0,25%`) tertinggal jauh di belakang **Silicon Valley (`18,56%`)**, **Tsukuba (`10,44%`)**, dan **Paris-Saclay (`10,31%`)**.
  * **Pipeline Warm Corporate Tenants (`2018–2025`):** Indonesia baru menyerap **`3,6%` (`200 / 5.487`)** paper CS kolaborasi korporasi di ASEAN-5 (`47` perusahaan di RI, `12` langsung dengan ITB: `Pertamina`, `Amazon`, `Samsung`, `Capital One`, `Huawei`, `SAP`, `MathWorks`, `Microsoft`, `Google`, `NTT`, `IBM`, `Cohere`, `Bloomberg`), serta **66 *Bridge Scientists*** terverifikasi lintas OpenAlex × Full-DBLP (`36` berafiliasi Indonesia).

---

## 3. Revenue Driver Tree, 3 Skenario, & Expected Value

*Probabilitas skenario netral (`25% / 50% / 25%`) diterapkan seragam untuk C dan D. Seluruh asumsi tanpa sumber publik diberi label **`ASUMSI`**.*

| Alternatif | Skenario (Prob.) | Target Pasar | Konversi *(ASUMSI)* | Klien | Harga Awal *(ASUMSI terkalibrasi)* | Pembaruan *(ASUMSI)* | Total Revenue (USD) | Ekuivalen (Rp Miliar) | Kontribusi EV (USD) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Ide C** | Konservatif (25%) | 120 perusahaan | 5,0% | 6,0 | $8.000 | $0 | $48.000 | Rp0,77 M | $12.000 |
| **Ide C** | Moderat (50%) | 200 perusahaan | 10,0% | 20,0 | $12.000 | $0 | $240.000 | Rp3,84 M | $120.000 |
| **Ide C** | Optimis (25%) | 300 perusahaan | 15,0% | 45,0 | $18.000 | $0 | $810.000 | Rp12,96 M | $202.500 |
| **Ide C** | **Expected Value** | — | — | — | — | — | — | **Rp5.35 M** | **$334,500** |
| **Ide D** | Konservatif (25%) | 10 kawasan | 10,0% | 1,0 | $30.000 | $5.000 (50% × $10k) | $35.000 | Rp0,56 M | $8.750 |
| **Ide D** | Moderat (50%) | 25 kawasan | 12,0% | 3,0 | $55.000 | $27.000 (60% × $15k) | $192.000 | Rp3,07 M | $96.000 |
| **Ide D** | Optimis (25%) | 40 kawasan | 15,0% | 6,0 | $85.000 | $92.400 (70% × $22k) | $602.400 | Rp9,64 M | $150.600 |
| **Ide D** | **Expected Value** | — | — | — | — | — | — | **Rp4.09 M** | **$255,350** |

---

## 4. Matriks Keputusan Tertimbang

| Kode | Kriteria | Bobot | Skor C | Tertimbang C | Skor D | Tertimbang D | Selisih (C − D) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| K1 | Potensi Revenue (Expected Value) | 25% | 4 | **1.00** | 4 | **1.00** | +0.00 |
| K2 | Kejelasan Pembeli & Akses Pasar | 20% | 4 | **0.80** | 3 | **0.60** | +0.20 |
| K3 | Kekuatan Bukti Data (Langsung dari DBLP & Data Terbuka) | 25% | 4 | **1.00** | 4 | **1.00** | +0.00 |
| K4 | Waktu Menuju Revenue (Time-to-Revenue) | 15% | 4 | **0.60** | 2 | **0.30** | +0.30 |
| K5 | Profil Risiko (Skor Tinggi = Risiko Lebih Rendah) | 15% | 4 | **0.60** | 2 | **0.30** | +0.30 |
| **TOTAL** | **Skor Tertimbang Total (Skala 1–5)** | **100%** | — | **4.00** | — | **3.20** | **+0.80** |

---

## 5. Uji Sensitivitas (`±10 pp` per Kriteria + *Switching Point Analysis*)

| Skenario Uji | Skor C | Skor D | Margin (C − D) | Pemenang | Berubah? |
| :--- | ---: | ---: | ---: | :--- | :--- |
| Base Case (Bobot Awal) | 4.00 | 3.20 | +0.80 | **Ide C** | Tidak |
| K1 (+10 pp): Potensi Revenue (Expected Value) | 4.00 | 3.31 | +0.69 | **Ide C** | Tidak |
| K1 (-10 pp): Potensi Revenue (Expected Value) | 4.00 | 3.09 | +0.91 | **Ide C** | Tidak |
| K2 (+10 pp): Kejelasan Pembeli & Akses Pasar | 4.00 | 3.17 | +0.82 | **Ide C** | Tidak |
| K2 (-10 pp): Kejelasan Pembeli & Akses Pasar | 4.00 | 3.23 | +0.78 | **Ide C** | Tidak |
| K3 (+10 pp): Kekuatan Bukti Data (Langsung dari DBLP & Data Terbuka) | 4.00 | 3.31 | +0.69 | **Ide C** | Tidak |
| K3 (-10 pp): Kekuatan Bukti Data (Langsung dari DBLP & Data Terbuka) | 4.00 | 3.09 | +0.91 | **Ide C** | Tidak |
| K4 (+10 pp): Waktu Menuju Revenue (Time-to-Revenue) | 4.00 | 3.06 | +0.94 | **Ide C** | Tidak |
| K4 (-10 pp): Waktu Menuju Revenue (Time-to-Revenue) | 4.00 | 3.34 | +0.66 | **Ide C** | Tidak |
| K5 (+10 pp): Profil Risiko (Skor Tinggi = Risiko Lebih Rendah) | 4.00 | 3.06 | +0.94 | **Ide C** | Tidak |
| K5 (-10 pp): Profil Risiko (Skor Tinggi = Risiko Lebih Rendah) | 4.00 | 3.34 | +0.66 | **Ide C** | Tidak |
| Stress Test 1: Ide D skala ASEAN + non-CS (K1_D=5, K3_D=5, bobot base) | 4.00 | 3.70 | +0.30 | **Ide C** | Tidak |
| Stress Test 2 (Switching Point): K1_D=5, K3_D=5 & w_K1=40%, w_K3=30%, w_K4/K5=7.5% | 4.00 | 4.25 | -0.25 | **Ide D** | Ya |

---

## 6. Verifikasi Silang Independen Task 1 & Task 2 (Langsung dari Parquet Full-DBLP)

| Alternatif | Metrik Diverifikasi | Angka Dilaporkan | Hasil Hitung Ulang Independen | Status |
| :--- | :--- | :--- | :--- | :--- |
| Ide C (Task 1) | Dataset terfilter (2015–2025, main track conf) | Rakha: 1,889,750 paper / 1,773,280 penulis | Verifikasi: 1,889,750 paper / 1,773,280 penulis | **COCOK 100% (diff = 0)** |
| Ide C (Task 1) | Greedy Max Coverage k=3 (2025: NeurIPS, EMNLP, ICCV) | Rakha: 47,499 vs Naive 45,044 (+5.45%) | Verifikasi: 47,499 vs Naive 45,044 (+5.45%) | **COCOK 100% (diff = 0; terbukti exhaustive optimal)** |
| Ide C (Task 1) | Greedy Max Coverage k=5 (2025: +ICASSP, +AAAI) | Rakha: 64,461 vs Naive 63,758 (+1.10%) | Verifikasi: 64,461 vs Naive 63,758 (+1.10%) | **COCOK 100% (diff = 0; terbukti exhaustive optimal)** |
| Ide C (Task 1) | Irisan Pasangan Tertinggi 2025: ACL & EMNLP | Rakha: 4,463 penulis (Jaccard = 0.1822, Lift = 8.80) | Verifikasi: 4,463 penulis (Jaccard = 0.1822) | **COCOK 100% (diff = 0)** |
| Ide C (Task 1) | Irisan ICLR & NeurIPS (2025) | Rakha: 5,717 penulis (Jaccard = 0.1631, 36.5% ICLR di NeurIPS) | Verifikasi: 5,717 penulis (Jaccard = 0.1631) | **COCOK 100% (diff = 0)** |
| Ide D (Task 2) | Full-DBLP 2015–2025: clean_inproceedings & jurnal formal | Rafa: 2,001,785 inproc + 1,920,218 jurnal formal | Verifikasi: 2,001,785 inproc + 1,920,218 jurnal formal | **COCOK 100% (diff = 0)** |
| Ide D (Task 2) | Klaster 1: AI_Autonomous (Conf + Jurnal, 2015–2025) | Rafa: 204,593 paper | CAGR 15–25 = 19.63% | Verifikasi: 204,593 (tanpa ws: 194,313, CAGR 20.22%) | **COCOK 100% (ws 5.0% tidak mengubah prioritas Fase 1)** |
| Ide D (Task 2) | Klaster 2: CyberPhysical_Mfg_Sec (Conf + Jurnal) | Rafa: 115,737 paper | CAGR 15–25 = 8.40% | Verifikasi: 115,737 (tanpa ws: 107,751, CAGR 9.26%) | **COCOK 100% (ws 6.9%, tetap #2)** |
| Ide D (Task 2) | Klaster 3: Robotics_EV_Control (Conf + Jurnal) | Rafa: 107,510 paper | CAGR 15–25 = 8.02% | Verifikasi: 107,510 (tanpa ws: 107,491, CAGR 8.05%) | **COCOK 100% (ws 0.0%, tetap #3)** |
| Ide D (Task 2) | Klaster 4 & 5: HealthTech_BioAI vs SmartAgri_EarthObs | Rafa: HealthTech 93,666 (4.37%) vs SmartAgri 92,885 (5.76%) | Verifikasi: HealthTech 93,666 (tanpa ws: 88,529) vs SmartAgri 92,885 | **COCOK 100% (catatan: tanpa ws, SmartAgri sedikit di atas HealthTech; 2025 turun krn EMBC/IGARSS=0)** |

**Temuan Audit Konsistensi Filter (Transparansi Metodologi):** Task 1 menerapkan filter bersama `not is_workshop and in_conf_prefix` (`1.889.750` paper), sedangkan Task 2 memuat `clean_inproceedings` 2015–2025 tanpa membuang workshop (`2.001.785` paper) untuk digabungkan ke Full-DBLP. Verifikasi silang independen di atas membuktikan bahwa perbedaan workshop (`5,0%–6,9%` pada 3 klaster) **tidak mengubah urutan 3 klaster utama maupun prioritas Fase 1/2** (hanya menukar posisi #4 dan #5 antara `HealthTech_BioAI` dan `SmartAgri_EarthObs`).

---

## 7. Risiko Utama, Batasan Jujur, & Mitigasi

### Risiko Alternatif C (Pilihan Utama — Fase 1)
1. **Penulis ≠ Peserta Konferensi:** Tidak semua penulis hadir fisik dan banyak peserta industri tidak menulis paper (NeurIPS 2024: `19.756` peserta vs `4.494` paper, `SRC-06`). *Mitigasi:* posisikan DBLP sebagai proksi jangkauan *active research talent* dan sandingkan dengan data peserta resmi.
2. **Jeda Indeksasi DBLP 2025 & Homonim:** `IGARSS`, `ICCCNT`, dan `EMBC` masih `0` di 2025 (`t1_01_dropped_from_top30.csv`), dan homonim DBLP dapat menggeser hitungan penulis unik. *Mitigasi:* dokumentasikan daftar venue terdampak di setiap laporan klien dan gunakan jendela multi-tahun.
3. **Risiko Replikasi Internal oleh Klien Besar:** *Mitigasi:* jual kecepatan eksekusi + kurasi benchmark harga sponsorship lintas event + paket *refresh* tahunan menjelang siklus anggaran Q1.

### Risiko Alternatif D (Inkubasi — Fase 2)
1. **Konsentrasi Pembeli & Siklus Pengadaan Publik/BUMN (`6–18 bulan`):** Gagal 1–2 tender publik menggerus mayoritas revenue, dan jadwal proyek strategis dapat bergeser (target groundbreaking Walini bergeser ke **Maret 2027**, `SRC-11`). *Mitigasi:* validasi WTP melalui *paid diagnostic sprint* 6–8 minggu bernilai lebih kecil sebelum kontrak penuh.
2. **Privasi Individu (*Bridge Scientists*):** Memprofilkan 66 peneliti bernama berisiko kepatuhan privasi / UU PDP bila diperjualbelikan sebagai daftar individu. *Mitigasi:* sajikan agregat per institusi/lab pada produk komersial, atau terapkan mekanisme *opt-in* untuk kontak langsung.
3. **Celah Cakupan Non-CS & Interpretasi Spasial:** Data saat ini hanya mencakup 5 klaster digital/CS (belum mencakup Material Maju/Energi/Agronomi Walini), dan ko-autorship/lift publikasi bukan kontrak sewa lahan maupun bukti mutlak kebutuhan gedung bersebelahan. *Mitigasi:* perluas kueri OpenAlex ke *Engineering/Materials/Energy* dan bermitra dengan konsultan masterplan fisik.

---

## 8. Daftar 12 Sumber Harga Publik & Data Eksternal Terverifikasi

| ID | Relevan | Item | Angka / Fakta Publik | Sumber |
| :--- | :--- | :--- | :--- | :--- |
| SRC-01 | Ide C | Paket Sponsorship ACL / EMNLP 2025 | Diamond $40.000; Platinum $27.500; Gold $15.000; Silver $9.000; Bronze $4.500 | [Tautan](https://2025.emnlp.org/assets/Sponsorship%20brochure%20for%20ACL%202025%20conferences.pdf) |
| SRC-02 | Ide C | Paket Sponsorship ACL 2026 (kenaikan tarif tahunan) | Diamond $50.000 (+25%); Platinum $35.000 (+27%); Gold $20.000 (+33%); Silver $12.000 (+33%) | [Tautan](https://2026.aaclnet.org/assets/Sponsorship%20brochure%20for%20ACL%202026%20Conferences%20-%202026-03-30.pdf) |
| SRC-03 | Ide C | Paket Sponsorship AAAI (AAAI-25 / AAAI-27) | Emerald $100.000; Diamond $50.000–$60.000; Platinum $30.000; Gold $20.000; Silver $10.000 | [Tautan](https://aaai.org/conference/aaai/aaai-27/become-a-sponsor/) |
| SRC-04 | Ide C | Paket Kemitraan IEEE ICRA 2026 (Robotika) | Platinum Partner $65.000; Gold Partner $50.000 | [Tautan](https://2026.ieee-icra.org/partners/partnership-levels-and-opportunities/) |
| SRC-05 | Ide C | Jumlah Sponsor Korporat Aktif di CVPR 2024 & ACL 2025 | CVPR 2024: 34 sponsor Platinum–Silver (15 Platinum, 17 Gold, 2 Silver); ACL 2025: 33 sponsor korporat | [Tautan](https://cvpr.thecvf.com/Conferences/2024/Sponsors?embed=true) |
| SRC-06 | Ide C | Peserta Resmi NeurIPS 2024 & CVPR 2024 | NeurIPS 2024: 19.756 total (16.777 in-person + 2.978 virtual); CVPR 2024: >12.000 peserta dari 76 negara | [Tautan](https://media.neurips.cc/Conferences/NeurIPS2024/NeurIPS2024-Fact_Sheet.pdf) |
| SRC-07 | Ide D | Pedoman Standar Minimal Billing Rate Tenaga Ahli INKINDO 2024–2025 | Ahli Muda S1 Rp27,3–30+ jt/bln; S2 Rp35,6–39+ jt/bln; S3 Rp45,9+ jt/bln; Madya/Utama Rp40–100+ jt/bln (Indeks DKI 1,000) | [Tautan](https://www.inkindo-dki.org/download-regulasi/pedoman-standar-minimal-tahun-2025) |
| SRC-08 | Ide D | Benchmark Internasional Hibah Studi Kelayakan Research & Innovation Park (U.S. EDA / UTSA) | Studi kelayakan multi-sektor penuh ~ $250.000–$350.000 | [Tautan](https://news.utsa.edu/2020/07/utsa-to-launch-feasibility-study-of-research-and-innovation-park/) |
| SRC-09 | Ide D | Jumlah Kawasan Ekonomi Khusus (KEK) Resmi di Indonesia | 25 KEK resmi (termasuk KEK Digital/Teknologi seperti KEK Nongsa 166,45 ha & KEK Singhasari 120,3 ha) | [Tautan](https://kek.go.id/id/media/press/kolaborasi-kek-bps-dan-hki-data-jadi-kunci-pertumbuhan-ekonomi) |
| SRC-10 | Ide D | Jaringan Science Techno Park (STP) PTNBH & Nasional Indonesia | 4 STP PTNBH utama (UI, ITB, IPB, UGM) + jaringan STP kampus/daerah (ITS, BTP Telkom, Solo, Cimahi, Puspiptek, BRIN) | [Tautan](https://kemdiktisaintek.go.id/news/article/pengembangan-stp-perguruan-tinggi-indonesia-semakin-diperkuat) |
| SRC-11 | Ide D (Audit Klaim) | Jadwal Groundbreaking Smart City Walini & Subang | Target Presiden Prabowo: Maret 2027 (menggeser target awal internal Danantara Januari 2027) | [Tautan](https://katadata.co.id/berita/industri/6b10fbe4b8e12/indonesia-akan-groundbreaking-smart-city-di-subang-dan-walini-pada-maret-2027) |
| SRC-12 | Audit Klaim | Verifikasi Jurnal Lev & Sougiannis (1996) | Journal of Accounting and Economics, Vol. 21, Issue 1, pp. 107–138 (BUKAN JFQA) | [Tautan](https://doi.org/10.1016/0165-4101(95)00410-6) |

---

## 9. Audit Lengkap "Klaim yang Perlu Dicek" (dari `Ideasi.docx`)

| Klaim | Status Audit | Temuan & Bukti |
| :--- | :--- | :--- |
| Lift ECOC -> OFC = 81,81 | **TERVERIFIKASI (Tubes 1 & 2026)** | Snapshot 2025: 81,81; Snapshot 2026: 80,25 (-1,91%, masih berlaku; t1_05_gemini_claims_check.csv). |
| Lift CoRL -> ICRA = 35,56 | **TERVERIFIKASI (Tubes 1 & 2026)** | Snapshot 2025: 35,56; Snapshot 2026: 37,16 (+4,51%, masih berlaku; t1_05_gemini_claims_check.csv). |
| Confidence ICCV -> CVPR = 69,5% | **TERVERIFIKASI (2025) / BERUBAH DI 2026** | Snapshot 2025: 69,51%; Snapshot 2026: 56,99% (-18,0% krn tambahan ICCV 2025; t1_05_gemini_claims_check.csv). Catatan: bukan loyalitas kehadiran. |
| Irisan ICLR–NeurIPS = 15.503 penulis | **TERVERIFIKASI (2025) / NAIK DI 2026** | Snapshot 2025: tepat 15.503; Snapshot 2026 (2015–2025 filter bersama): naik ke 17.503 (khusus 2025 saja: 5.717 penulis, Jaccard 0,1631). |
| CVPR = 5,23 penulis/paper | **TERVERIFIKASI (Tubes 1 & 2026)** | Tepat 5,23 penulis/paper di kedua snapshot (output/task2 & dblp_2026_12_01/output/task2). |
| 485.151 transaksi >=3 venue; maks 92 / 341 venue | **TERVERIFIKASI (2025) + PERINGATAN HOMONIM** | Tubes 1 (2025): tepat 485.151 Author-Year >=3, maks 92/341. Snapshot 2026: 523.194 Author-Year >=3, maks 85/332. Ekstrem dipengaruhi homonim DBLP. |
| Harga paket sponsorship konferensi CS ($50k–$250k) | **TERVERIFIKASI SEBAGIAN & DIPERBARUI** | Tarif resmi publik: ACL 2025 $4,5k–$40k; ACL 2026 $12k–$50k; AAAI $10k–$100k; IEEE ICRA 2026 Gold $50k / Platinum $65k (SRC-01..04). Angka $250k tidak ditemukan di brosur publik. |
| Tarif studi konsultasi kawasan inovasi / STP | **TERVERIFIKASI VIA BENCHMARK RESMI** | INKINDO 2025: billing rate Rp27,3–100+ jt/bln (tim 4–5 ahli x 3–4 bln ~ Rp480 jt–Rp1,36 M / $30k–$85k); studi penuh U.S. EDA/UTSA ~$250k–$350k (SRC-07, SRC-08). |
| Walini: groundbreaking Januari 2027, 350–400 ha + 600 ha R&D | **DIKOREKSI (GROUND-BREAKING MARET 2027)** | Katadata Des 2026 (SRC-11): Presiden Prabowo menetapkan target Maret 2027 (menggeser target internal awal Januari 2027). |
| Peserta NeurIPS 2024 (16.777 fisik) & CVPR 2024 (>12.000) | **TERVERIFIKASI RESMI** | NeurIPS 2024 Fact Sheet (SRC-06): 19.756 total (16.777 fisik + 2.978 virtual). CVPR 2024 Wrap Release: >12.000 peserta dari 76 negara. |
| Lev & Sougiannis (1996) terbit di JFQA | **DIKOREKSI (SALAH JURNAL)** | Terbit di Journal of Accounting and Economics, Vol. 21, Issue 1, pp. 107–138 (DOI: 10.1016/0165-4101(95)00410-6, SRC-12) — BUKAN JFQA. |
| Jeda waktu 1–3 thn / GPU 4–8 mgg / saham / keamanan 6–18 bln | **DITOLAK / TIDAK DIPAKAI** | Tidak didukung sumber primer (klaim keamanan bertentangan dengan bukti). Tidak dipakai pada Alternatif C maupun D. |
