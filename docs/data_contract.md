# Data Contract — Proyek Big Data Hospital Readmission (Pilihan A)

Dokumen ini menjadi **kesepakatan skema dan aturan ETL** antara Anggota 1 (Arsitektur), Anggota 2 (Pentaho PDI), Anggota 3 (MySQL, MongoDB & Scheduler), dan Anggota 4 (Hadoop & Analitik Soal 4) agar seluruh anggota dapat bekerja paralel tanpa *blocker*.

---

## 1. Sumber Input (2 Format Berbeda)

1. **Sumber 1 (CSV):** `dataset/diabetic_data.csv`
   - Jumlah baris mentah: `101.766` baris, `50` kolom.
2. **Sumber 2 (JSON — hasil konversi `IDS_mapping.csv`):**
   - `dataset/admission_types.json` → kunci `id` ↔ `admission_type_id`
   - `dataset/discharge_dispositions.json` → kunci `id` ↔ `discharge_disposition_id`
   - `dataset/admission_sources.json` → kunci `id` ↔ `admission_source_id`
3. **Dataset Simulasi Error Handling:** `dataset/diabetic_data_with_errors.csv`
   - Berisi `1.000` baris valid pertama + `10` baris error buatan untuk membuktikan step *Error Handling* di PDI menangkap baris rusak tanpa membuat pipeline crash.

---

## 2. Aturan Transformasi ETL (Acuan Soal 1 & Soal 2)

| Tahap | Aturan Spesifik | Dampak Data |
| :--- | :--- | :--- |
| **Integrasi (Lookup)** | `Stream Lookup` dari 3 file JSON ke kolom `admission_type_id`, `discharge_disposition_id`, dan `admission_source_id`. | Menambah 3 kolom deskripsi: `admission_type_desc`, `discharge_disposition_desc`, `admission_source_desc`. |
| **Validasi & Error Handling** | Validasi sebelum filtering:<br>- `encounter_id`: wajib ada & integer > 0<br>- `time_in_hospital`: integer rentang `1..14`<br>- `num_lab_procedures`, `num_procedures`, `num_medications`: integer `>= 0`<br>- `readmitted`: harus salah satu dari `NO`, `>30`, `<30` | Baris gagal dialirkan ke `pentaho/logs/etl_error_rows.csv` (beserta `error_timestamp`, `error_count`, `error_descriptions`, `error_fields`, `error_codes`). |
| **Filtering Data** | Buang baris dengan:<br>1. `gender = 'Unknown/Invalid'` (`3` baris)<br>2. Pasien meninggal (`discharge_disposition_id` IN `11, 19, 20, 21` — `1.652` baris) | Total `1.655` baris terfilter keluar (dicatat ke `pentaho/logs/filtered_out_rows.csv`). Sisa `100.111` baris bersih. |
| **Handling Missing Values** | - Ganti `?` → `"Unknown"` pada `race` (2.273), `medical_specialty` (49.949), `payer_code` (40.256), `diag_1` (21), `diag_2` (358), `diag_3` (1.423).<br>- Ganti `None` → `"Not Tested"` pada `max_glu_serum` (96.420) dan `A1Cresult` (84.748).<br>- Ganti nilai lookup `NULL` / `Not Available` / `Not Mapped` → `"Unknown"`. | Tidak ada lagi nilai `?` atau `NULL` mentah pada data akhir. |
| **Drop Kolom** | Hapus `weight` (`96,9%` kosong), `examide` (100% `"No"`), dan `citoglipton` (100% `"No"`). | Menghemat penyimpanan dan menghilangkan fitur tanpa variasi. |

---

## 3. Skema Output 1 — MySQL (Data Terstruktur / Relasional)

- **Database:** `db_hospital_readmission`
- **Tabel Utama:** `patient_encounters` (`25` kolom)
- **Sampel Data untuk Uji Anggota 3 & 4:** `dataset/samples/sample_clean_mysql.csv` (`100` baris bersih)

### DDL MySQL Siap Pakai (untuk Anggota 3)
```sql
CREATE DATABASE IF NOT EXISTS db_hospital_readmission;
USE db_hospital_readmission;

CREATE TABLE IF NOT EXISTS patient_encounters (
    encounter_id               INT PRIMARY KEY,
    patient_nbr                INT NOT NULL,
    race                       VARCHAR(50) NOT NULL,
    gender                     VARCHAR(20) NOT NULL,
    age                        VARCHAR(20) NOT NULL,
    admission_type_id          INT NOT NULL,
    admission_type_desc        VARCHAR(100) NOT NULL,
    discharge_disposition_id   INT NOT NULL,
    discharge_disposition_desc VARCHAR(200) NOT NULL,
    admission_source_id        INT NOT NULL,
    admission_source_desc      VARCHAR(150) NOT NULL,
    time_in_hospital           INT NOT NULL,
    payer_code                 VARCHAR(20) NOT NULL,
    medical_specialty          VARCHAR(100) NOT NULL,
    num_lab_procedures         INT NOT NULL,
    num_procedures             INT NOT NULL,
    num_medications            INT NOT NULL,
    number_outpatient          INT NOT NULL,
    number_emergency           INT NOT NULL,
    number_inpatient           INT NOT NULL,
    diag_1                     VARCHAR(20) NOT NULL,
    diag_2                     VARCHAR(20) NOT NULL,
    diag_3                     VARCHAR(20) NOT NULL,
    number_diagnoses           INT NOT NULL,
    readmitted                 VARCHAR(10) NOT NULL,
    INDEX idx_readmitted (readmitted),
    INDEX idx_age (age),
    INDEX idx_specialty (medical_specialty),
    INDEX idx_admission_type (admission_type_desc)
);
```

*(Opsional untuk Soal 2.3 / Logging Table di MySQL — jika ingin menyimpan log error juga di database selain file log)*:
```sql
CREATE TABLE IF NOT EXISTS etl_error_log (
    id                 INT AUTO_INCREMENT PRIMARY KEY,
    error_timestamp    DATETIME,
    encounter_id       VARCHAR(50),
    error_count        INT,
    error_fields       VARCHAR(255),
    error_descriptions TEXT,
    error_codes        VARCHAR(100)
);
```

---

## 4. Skema Output 2 — MongoDB (Profil Obat & Hasil Lab Semi-Terstruktur)

- **Host & Port:** `localhost:27017`
- **Database:** `db_hospital_readmission`
- **Koleksi:** `patient_medication_profiles` (`30` field)
- **Sampel Data untuk Uji Anggota 3 & 4:** `dataset/samples/sample_clean_mongodb.json` (`100` dokumen bersih)

### Contoh Struktur Dokumen MongoDB
```json
{
  "encounter_id": 149190,
  "patient_nbr": 55629189,
  "age": "[10-20)",
  "gender": "Female",
  "max_glu_serum": "Not Tested",
  "A1Cresult": "Not Tested",
  "change": "Ch",
  "diabetesMed": "Yes",
  "readmitted": ">30",
  "metformin": "No",
  "repaglinide": "No",
  "nateglinide": "No",
  "chlorpropamide": "No",
  "glimepiride": "No",
  "acetohexamide": "No",
  "glipizide": "No",
  "glyburide": "No",
  "tolbutamide": "No",
  "pioglitazone": "No",
  "rosiglitazone": "No",
  "acarbose": "No",
  "miglitol": "No",
  "troglitazone": "No",
  "tolazamide": "No",
  "insulin": "Up",
  "glyburide-metformin": "No",
  "glipizide-metformin": "No",
  "glimepiride-pioglitazone": "No",
  "metformin-rosiglitazone": "No",
  "metformin-pioglitazone": "No"
}
```

**Kenapa dipisah seperti ini (Bahan Argumen Soal 1 & Soal 3):**
- **MySQL** menangani data transaksional kunjungan pasien yang kaku, terstruktur, dan optimal untuk agregasi statistik (`AVG`, `COUNT`, `GROUP BY`).
- **MongoDB** menangani profil 21 jenis obat diabetes & hasil uji lab yang bersifat *sparse* (mayoritas bernilai `"No"`/`"Not Tested"`) sehingga lebih fleksibel disimpan dalam format dokumen tanpa membebani lebar skema tabel relasional.
- Kedua database tetap dapat dihubungkan secara logis lewat kunci bersama **`encounter_id`** dan **`patient_nbr`**.
