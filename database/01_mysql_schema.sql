-- ============================================================================
-- Soal 3.1 (Anggota 3) — Skema Basis Data Relasional MySQL
-- Proyek Big Data: Analisis Hospital Readmission Pasien Diabetes (130-US)
-- Sesuai docs/data_contract.md (25 kolom bersih, target 100.111 baris)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS db_hospital_readmission
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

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
    INDEX idx_patient_nbr (patient_nbr),
    INDEX idx_readmitted (readmitted),
    INDEX idx_age (age),
    INDEX idx_specialty (medical_specialty),
    INDEX idx_admission_type (admission_type_desc)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabel logging error opsional (selaras dengan docs/data_contract.md)
CREATE TABLE IF NOT EXISTS etl_error_log (
    id                 INT AUTO_INCREMENT PRIMARY KEY,
    error_timestamp    DATETIME,
    encounter_id       VARCHAR(50),
    error_count        INT,
    error_fields       VARCHAR(255),
    error_descriptions TEXT,
    error_codes        VARCHAR(100)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Query verifikasi (jalankan setelah 03_load_mysql.ktr selesai):
-- SHOW TABLES;
-- DESCRIBE patient_encounters;
-- SELECT COUNT(*) AS total_rows FROM patient_encounters;  -- Target: 100111
-- SELECT * FROM patient_encounters LIMIT 5;
