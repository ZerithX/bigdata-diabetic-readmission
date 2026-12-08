# Proyek Big Data — Analisis Hospital Readmission Pasien Diabetes (130-US Hospitals)

Proyek kelompok untuk mata kuliah Big Data menggunakan **Pentaho Data Integration (PDI 9.4)**, **Hadoop (MapReduce Python)**, **MySQL**, dan **MongoDB**.

## Ringkasan Studi Kasus & Dataset
- **Topik:** Analisis Tingkat Rawat Inap Ulang (*Hospital Readmission*) dan Efisiensi Layanan Pasien Diabetes pada 130 Rumah Sakit.
- **Sumber Dataset:** *Diabetes 130-US Hospitals for Years 1999–2008* (UCI Machine Learning Repository, ID 296)
  - **Sumber 1 (CSV):** `dataset/diabetic_data.csv` (101.766 baris, 50 kolom).
  - **Sumber 2 (JSON):** `dataset/admission_types.json`, `dataset/discharge_dispositions.json`, dan `dataset/admission_sources.json` (hasil konversi dari `dataset/IDS_mapping.csv`).

## Struktur Workspace
```text
project-bigdata-kesehatan/
├── dataset/
│   ├── diabetic_data.csv              # Sumber 1 (CSV mentah - 101.766 baris)
│   ├── IDS_mapping.csv                # Referensi asli UCI
│   ├── admission_types.json           # Sumber 2a (JSON lookup)
│   ├── discharge_dispositions.json    # Sumber 2b (JSON lookup)
│   ├── admission_sources.json         # Sumber 2c (JSON lookup)
│   ├── diabetic_data_with_errors.csv  # Dataset simulasi Error Handling (1.010 baris)
│   └── samples/                       # Sampel 100 baris output bersih untuk Anggota 3 & 4
├── docs/
│   └── data_contract.md               # Kontrak skema MySQL, MongoDB & aturan ETL
├── scripts/
│   └── prepare_etl_inputs.py          # Skrip konversi JSON & pembuat data uji
├── pentaho/                           # [Anggota 2 & 3] Medallion 4-Stage ETL (.ktr & .kjb)
│   ├── 01_extract_integrate.ktr       # [Anggota 2] Raw -> Bronze (Extract CSV + 3 JSON & Stream Lookup)
│   ├── 02_validate_clean_split.ktr    # [Anggota 2] Bronze -> Silver (Validator + Error Handling, Filter, Missing Values, Split)
│   ├── 03_load_mysql.ktr              # [Anggota 3] Silver -> Gold SQL (Load ke MySQL patient_encounters)
│   ├── 04_load_mongodb.ktr            # [Anggota 3] Silver -> Gold NoSQL (Load ke MongoDB patient_medication_profiles)
│   ├── job_etl_hospital_readmission.kjb # [Anggota 3] Orkestrasi sekuensial 01 -> 02 -> 03 -> 04 + Built-in Scheduler
│   ├── logs/                          # Error log & audit filter
│   └── staging/                       # Checkpoint Bronze & Silver CSV (diabaikan Git)
├── hadoop/                            # [Anggota 4] mapper.py & reducer.py
├── database/                          # [Anggota 3 & 4] Skrip SQL MySQL & query MongoDB
├── laporan/                           # [Anggota 1] Dokumen laporan akhir
└── screenshots/                       # [Semua Anggota] Bukti screenshot per soal
```

## Pembagian Tugas Kelompok (4 Orang)

| Anggota | Soal & Bobot | Folder Kerja | Tugas Utama |
| :--- | :--- | :--- | :--- |
| **Anggota 1** | **Soal 1 (15%)** + Finalisasi | `laporan/`, `docs/` | Deskripsi bisnis & dataset, diagram arsitektur pipeline Big Data, peran SI menjaga kualitas data, dan kompilasi laporan akhir + kelengkapan screenshot. |
| **Anggota 2** | **Soal 2 — Pentaho PDI (35%)** | `pentaho/`, `dataset/`, `scripts/` | Menyiapkan workspace & Data Contract, merancang Transformation PDI (`.ktr`): Extract CSV+JSON, Stream Lookup, Filtering, Handling Missing Values, Error Handling + bukti log error, serta koneksi awal MongoDB. |
| **Anggota 3** | **Soal 3 — Database & Scheduler (20%)** | `database/`, `pentaho/` | Membuat tabel MySQL (`patient_encounters`) & memverifikasi koleksi MongoDB (`patient_medication_profiles`), menyambungkan step `Table Output` MySQL pada `.ktr`, lalu membuat Job PDI (`.kjb`) + built-in scheduler otomatis. |
| **Anggota 4** | **Soal 4 (30%)** + **Hadoop Python** | `hadoop/`, `database/`, `laporan/` | Membuat `mapper.py` & `reducer.py` untuk Hadoop MapReduce, menjalankan query agregasi MySQL & MongoDB, dan menyusun minimal 3 rekomendasi keputusan bisnis strategis berbasis data. |

## Panduan Kolaborasi Anti-Konflik
1. Selalu jalankan `git pull` sebelum mulai bekerja.
2. Kerjakan file hanya di folder bagian masing-masing sesuai tabel di atas.
3. Simpan semua screenshot di `screenshots/` dengan penamaan rapi, misal: `soal2_01_canvas_pdi.png`, `soal2_02_error_log.png`, `soal3_01_mysql_table.png`.
4. Baca [docs/data_contract.md](docs/data_contract.md) sebelum membuat tabel database atau query analitik agar nama kolom 100% sinkron.
