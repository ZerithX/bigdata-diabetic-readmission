# Panduan Eksekusi Medallion 4-Stage (Anggota 2 & Anggota 3)

Pipeline Pentaho PDI 9.4 mengikuti arsitektur **Medallion (`Raw → Bronze → Silver → Gold DB`)** secara sekuensial agar kanvas mudah dibaca, mencegah *partial load*, dan **zero Git conflict** antara Anggota 2 dan Anggota 3:

```text
[Raw: dataset/]
      │
      ▼  01_extract_integrate.ktr          [Anggota 2 — Soal 2.1] (8 step)
[Bronze: pentaho/staging/bronze_integrated.csv] (53 kolom, 101.766 baris)
      │
      ▼  02_validate_clean_split.ktr       [Anggota 2 — Soal 2.2 & 2.3] (12 step)
[Silver: stg_encounters_mysql.csv (25 cols) & stg_medications_mongodb.csv (30 cols)] (100.111 baris)
      │
      ├──▶  03_load_mysql.ktr              [Anggota 3 — Soal 3.1 MySQL] (2 step)
      └──▶  04_load_mongodb.ktr            [Anggota 3 — Soal 3.1 MongoDB] (2 step)
      ▲
      └── Dirangkai sekuensial (01 → 02 → 03 → 04) oleh job_etl_hospital_readmission.kjb [Anggota 3 — Soal 3.2]
```

---

## Bagian A — Panduan untuk Anggota 2 (Verifikasi di Spoon & Screenshot Soal 2)

### 1. Skenario 1 — Eksekusi Penuh Data Normal (`01 → 02`)
1. Buka `D:\pdi-ce-9.4.0.0-343\data-integration\Spoon.bat`.
2. **Jalankan Stage 1:** Buka `pentaho/01_extract_integrate.ktr` → klik **Run (▶)** (default `INPUT_CSV = diabetic_data.csv`).
   - Pastikan selesai hijau (<1 detik), output `101.766` baris ke `pentaho/staging/bronze_integrated.csv` (`53` kolom).
3. **Jalankan Stage 2:** Buka `pentaho/02_validate_clean_split.ktr` → klik **Run (▶)** (default `BRONZE_FILE = bronze_integrated`).
   - Verifikasi *Step Metrics* (<1 detik):
     - `Read Bronze - Integrated CSV`: `101.766` baris
     - `Validate Clinical Data`: `101.766` lolos, `0` error
     - `Log Filtered Out Rows`: `1.655` baris (`3` gender invalid + `1.652` pasien meninggal)
     - `Silver Staging - MySQL CSV`: **`100.111` baris** (`25` kolom)
     - `Silver Staging - MongoDB CSV`: **`100.111` baris** (`30` kolom)

### 2. Skenario 2 — Simulasi Error Handling (`01 → 02`, Wajib Soal 2.3)
1. Jalankan `01_extract_integrate.ktr` dengan tab **Parameters**:
   - `INPUT_CSV` → `diabetic_data_with_errors.csv`
   - `BRONZE_FILE` → `bronze_errtest`
2. Jalankan `02_validate_clean_split.ktr` dengan tab **Parameters**:
   - `BRONZE_FILE` → `bronze_errtest`
   - `ERROR_LOG_FILE` → `etl_error_rows_simulation`
   - `STG_MYSQL_FILE` → `stg_mysql_errtest`
   - `STG_MONGO_FILE` → `stg_mongo_errtest`
3. Buktikan di *Step Metrics*: transformasi tetap **hijau (sukses / tidak crash)** dan tepat **`10` baris error** tercatat di `pentaho/logs/etl_error_rows_simulation.csv`.

### 3. Checklist 7 Screenshot Wajib Anggota 2 (Simpan di `screenshots/`)
- [ ] `soal2_01_canvas_01_extract_integrate.png` — Kanvas penuh `01_extract_integrate.ktr` (8 step, muat 1 layar).
- [ ] `soal2_02_lookup_preview.png` — Preview data setelah `Lookup Admission Source` (3 kolom `*_desc` terisi teks).
- [ ] `soal2_03_canvas_02_validate_clean.png` — Kanvas penuh `02_validate_clean_split.ktr` (12 step + garis merah Error Handling).
- [ ] `soal2_04_cleaning_preview.png` — Preview data setelah `Handle Missing Values` (`?` → `Unknown`, `None` → `Not Tested`).
- [ ] `soal2_05_step_metrics_normal.png` — Tab *Step Metrics* Stage 2 skenario normal (`101.766` → `1.655` filtered → `100.111` Silver).
- [ ] `soal2_06_step_metrics_error.png` — Tab *Step Metrics* Stage 2 skenario error (`1.010` → `10` error ke `Log Error Rows (CSV)`).
- [ ] `soal2_07_error_log_contents.png` — Isi `pentaho/logs/etl_error_rows_simulation.csv` menampilkan 10 baris error + kode & deskripsinya.

---

## Bagian B — Panduan Handoff untuk Anggota 3 (Output Database & Scheduler — Soal 3)

Anggota 3 **tidak perlu mengedit** `01_extract_integrate.ktr` maupun `02_validate_clean_split.ktr`. Cukup jalankan `01` dan `02` untuk menghasilkan 2 file bersih di `pentaho/staging/`, lalu buat 3 file berikut:

### 1. Buat `pentaho/03_load_mysql.ktr` *(Stage 3 — Output MySQL)*
1. Jalankan DDL `db_hospital_readmission.patient_encounters` dari `docs/data_contract.md` di MySQL Workbench / phpMyAdmin.
2. Buat Transformation baru dengan **2 step**:
   - **Step 1 (`CSV file input`):** Baca `${Internal.Transformation.Filename.Directory}/staging/stg_encounters_mysql.csv` (delimiter `,`, header `Y`, klik *Get Fields*).
   - **Step 2 (`Table output`):** Koneksi MySQL `db_hospital_readmission`, Target Table = `patient_encounters`, centang **Truncate table**, centang **Specify database fields** → klik **Get fields**.
3. Verifikasi di MySQL: `SELECT COUNT(*) FROM patient_encounters;` → hasil wajib **`100111`**.

### 2. Buat `pentaho/04_load_mongodb.ktr` *(Stage 4 — Output MongoDB)*
1. Buat Transformation baru dengan **2 step**:
   - **Step 1 (`CSV file input`):** Baca `${Internal.Transformation.Filename.Directory}/staging/stg_medications_mongodb.csv` (delimiter `,`, header `Y`, klik *Get Fields*; pastikan `encounter_id` & `patient_nbr` bertipe `Integer`).
   - **Step 2 (`MongoDB output`):**
     - Tab *Configure connection*: Host = `127.0.0.1`, Port = `27017`
     - Tab *Output options*: Database = `db_hospital_readmission`, Collection = `patient_medication_profiles`, Batch insert size = `1000`, centang **Truncate collection**
     - Tab *Mongo document fields*: klik **Get fields** (30 field).
2. Verifikasi di **MongoDB Compass**: koleksi `patient_medication_profiles` berisi **`100.111` dokumen**.

### 3. Buat `pentaho/job_etl_hospital_readmission.kjb` *(Orkestrasi Sekuensial + Built-in Scheduler)*
Rangkai secara **sekuensial** di Job baru:
- **Start** *(klik 2× → centang **Repeat**, pilih **Daily** / **Interval 1 jam**)*
- → **File Exists** *(cek `../dataset/diabetic_data.csv` ada)*
- → **Transformation 1:** `${Internal.Job.Filename.Directory}/01_extract_integrate.ktr`
- → **Transformation 2:** `${Internal.Job.Filename.Directory}/02_validate_clean_split.ktr`
- → **Transformation 3:** `${Internal.Job.Filename.Directory}/03_load_mysql.ktr`
- → **Transformation 4:** `${Internal.Job.Filename.Directory}/04_load_mongodb.ktr`
- → **Success** *(tambah panah merah ke **Write To Log** jika salah satu step gagal)*.
