// ============================================================================
// Soal 3.1 (Anggota 3) — Inisialisasi & Indeks Basis Data NoSQL MongoDB
// Jalankan via: mongosh database/02_mongodb_setup.js
// Target: db_hospital_readmission.patient_medication_profiles (100.111 dokumen)
// ============================================================================

const dbName = "db_hospital_readmission";
const colName = "patient_medication_profiles";

const hospitalDb = db.getSiblingDB(dbName);

if (!hospitalDb.getCollectionNames().includes(colName)) {
  hospitalDb.createCollection(colName);
  print(`[OK] Koleksi '${colName}' dibuat di database '${dbName}'.`);
} else {
  print(`[INFO] Koleksi '${colName}' sudah ada di database '${dbName}'.`);
}

// Indeks kunci penghubung (encounter_id, patient_nbr) & field analitik utama
hospitalDb[colName].createIndex({ encounter_id: 1 }, { unique: true, name: "idx_encounter_id_unique" });
hospitalDb[colName].createIndex({ patient_nbr: 1 }, { name: "idx_patient_nbr" });
hospitalDb[colName].createIndex({ readmitted: 1 }, { name: "idx_readmitted" });
hospitalDb[colName].createIndex({ A1Cresult: 1, readmitted: 1 }, { name: "idx_a1c_readmitted" });

print("[OK] Daftar indeks aktif:");
printjson(hospitalDb[colName].getIndexes());

const docCount = hospitalDb[colName].countDocuments();
print(`[INFO] Jumlah dokumen saat ini: ${docCount} (target setelah 04_load_mongodb.ktr: 100111)`);
