# Task 0 — Kesepakatan Data Final & Audit Konsistensi (UAS Project 2)

**Penanggung Jawab:** Anggota 3 (Boye Mangaratua Ginting — 13523127)  
**Snapshot Resmi Kelompok:** **`dblp-2026-12-01`** (DOI `10.4230/dblp.xml.2026-12-01`)

---

## 1. Filter Bersama Final (Kesepakatan Kelompok pada `project2/UAS`)

```python
df = df.query("2015 <= year <= 2025 and not is_workshop and in_conf_prefix")
long = df.explode("author_id")[["author_id", "venue_key", "year"]].drop_duplicates()
```

* **Pembaruan batas tahun (`2024` → `2025`):** Catatan awal Task 0 mengusulkan berhenti di 2024 karena sejumlah venue belum terindeks di 2025 (`IGARSS`, `ICCCNT`, `EMBC`, `CoRL` = 0 pada 2025; `-19,09%` venue main-track). Kelompok kemudian menyepakati **rentang `2015–2025`** pada snapshot `dblp-2026-12-01` agar analisis mencakup data terkini 2025, dengan syarat **jeda indeksasi 2025 dicatat eksplisit** (Task 1 mencatat 8 venue yang keluar dari Top-30 di `t1_01_dropped_from_top30.csv`; Task 2 menyajikan `CAGR 2015–2024` berdampingan dengan `CAGR 2015–2025`).
* **Perlakuan workshop & prefix:** Mengeluarkan `is_workshop=True` (`109,593` baris) dan `in_conf_prefix=False` (`3,161` baris) pada analisis konferensi utama.
* **Definisi penulis unik:** 1 `author_id` dihitung sekali per `(venue_key, year)` (`7,447,516` entri author-paper → `6,159,990` tripel unik).

---

## 2. Audit Kepatuhan Filter Lintas Task 1 & Task 2

| Peran | Cakupan Data yang Dipakai | Jumlah Baris | Status Rekonsiliasi (Verifikasi Independen) |
| :--- | :--- | ---: | :--- |
| **Task 1 (Rakha — Ide C)** | `clean_inproceedings` (`2015–2025`, `not is_workshop`, `in_conf_prefix`) | `1.889.750` paper (`1.773.280` penulis unik) | **COCOK 100% (`diff = 0` baris & `0` penulis)** dengan hitung ulang independen. |
| **Task 2 (Rafa — Ide D)** | Full-DBLP (`clean_inproceedings` `2.001.785` + jurnal formal `1.920.218` + CoRR `770.313` + `data` `22.241` + `proceedings` `22.380`) + OpenAlex CS | `4.736.937` record Full-DBLP | **COCOK 100% (`diff = 0`)** pada seluruh 5 klaster. *Catatan audit:* Task 2 memuat `clean_inproceedings` tanpa filter `not is_workshop` (`5,0%–6,9%` selisih di 3 klaster); uji silang Task 3 memastikan urutan 3 klaster teratas & prioritas Fase 1/2 **tidak berubah**. |
