"""
Prepare ETL input files for the Big Data Hospital Readmission project:
1. Convert dataset/IDS_mapping.csv into 3 clean JSON lookup files:
   - dataset/admission_types.json
   - dataset/discharge_dispositions.json
   - dataset/admission_sources.json
2. Create dataset/diabetic_data_with_errors.csv (1,000 real rows + 10 synthetic error rows)
   for testing Pentaho PDI Error Handling & Logging (Soal 2.3).
3. Generate 100-row clean samples matching docs/data_contract.md (Pilihan A)
   so Anggota 3 & Anggota 4 can work in parallel without waiting for full .ktr execution:
   - dataset/samples/sample_clean_mysql.csv
   - dataset/samples/sample_clean_mongodb.json
"""

from pathlib import Path
import csv
import json


ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT / "dataset"
SAMPLES_DIR = DATASET_DIR / "samples"
SAMPLES_DIR.mkdir(parents=True, exist_ok=True)

UNKNOWN_DESCRIPTIONS = {
    "",
    "NULL",
    "Not Available",
    "Not Mapped",
    "Unknown/Invalid",
}

EXPIRED_DISCHARGE_IDS = {"11", "19", "20", "21"}

MISSING_Q_COLS = [
    "race",
    "payer_code",
    "medical_specialty",
    "diag_1",
    "diag_2",
    "diag_3",
]

MYSQL_COLUMNS = [
    "encounter_id",
    "patient_nbr",
    "race",
    "gender",
    "age",
    "admission_type_id",
    "admission_type_desc",
    "discharge_disposition_id",
    "discharge_disposition_desc",
    "admission_source_id",
    "admission_source_desc",
    "time_in_hospital",
    "payer_code",
    "medical_specialty",
    "num_lab_procedures",
    "num_procedures",
    "num_medications",
    "number_outpatient",
    "number_emergency",
    "number_inpatient",
    "diag_1",
    "diag_2",
    "diag_3",
    "number_diagnoses",
    "readmitted",
]

MEDICATION_COLUMNS = [
    "metformin",
    "repaglinide",
    "nateglinide",
    "chlorpropamide",
    "glimepiride",
    "acetohexamide",
    "glipizide",
    "glyburide",
    "tolbutamide",
    "pioglitazone",
    "rosiglitazone",
    "acarbose",
    "miglitol",
    "troglitazone",
    "tolazamide",
    "insulin",
    "glyburide-metformin",
    "glipizide-metformin",
    "glimepiride-pioglitazone",
    "metformin-rosiglitazone",
    "metformin-pioglitazone",
]


def parse_ids_mapping(mapping_csv: Path) -> dict[str, dict[int, str]]:
    """Split stacked IDS_mapping.csv into three normalized dictionaries."""
    sections = {
        "admission_type_id": {},
        "discharge_disposition_id": {},
        "admission_source_id": {},
    }
    current_section = None

    with mapping_csv.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        for row in reader:
            if not row or all(cell.strip() == "" for cell in row):
                continue
            key = row[0].strip()
            val = row[1].strip() if len(row) > 1 else ""

            if key in sections:
                current_section = key
                continue

            if current_section and key.isdigit():
                cleaned_val = "Unknown" if val in UNKNOWN_DESCRIPTIONS else val
                sections[current_section][int(key)] = cleaned_val

    return sections


def write_lookup_jsons(sections: dict[str, dict[int, str]]) -> None:
    file_map = {
        "admission_type_id": DATASET_DIR / "admission_types.json",
        "discharge_disposition_id": DATASET_DIR / "discharge_dispositions.json",
        "admission_source_id": DATASET_DIR / "admission_sources.json",
    }

    for section_key, out_path in file_map.items():
        records = [
            {"id": item_id, "description": desc}
            for item_id, desc in sorted(sections[section_key].items())
        ]
        with out_path.open("w", encoding="utf-8") as f:
            json.dump(records, f, indent=2, ensure_ascii=False)
        print(f"Wrote {out_path.name}: {len(records)} records")


def create_error_test_csv(source_csv: Path, target_csv: Path) -> None:
    """Create 1,000 real rows + 10 synthetic error rows for PDI Error Handling verification."""
    with source_csv.open("r", encoding="utf-8", newline="") as fin:
        reader = csv.DictReader(fin)
        fieldnames = reader.fieldnames
        first_1000 = []
        for idx, row in enumerate(reader):
            if idx >= 1000:
                break
            first_1000.append(row)

    template = dict(first_1000[1])  # valid Female/Male non-expired row

    def make_bad(encounter_id: str, **overrides: str) -> dict[str, str]:
        row = dict(template)
        row["encounter_id"] = encounter_id
        row.update(overrides)
        return row

    error_rows = [
        make_bad("99900001", time_in_hospital="INVALID"),          # non-integer time_in_hospital
        make_bad("99900002", time_in_hospital="-3"),               # negative time_in_hospital
        make_bad("99900003", time_in_hospital="99"),               # out-of-range (>14)
        make_bad("", time_in_hospital="3"),                        # empty encounter_id
        make_bad("ERR00005", time_in_hospital="4"),                # non-numeric encounter_id
        make_bad("99900006", num_lab_procedures="ABC"),            # non-numeric lab count
        make_bad("99900007", num_lab_procedures="-10"),            # negative lab count
        make_bad("99900008", num_medications="TEN"),               # non-numeric med count
        make_bad("99900009", readmitted="MAYBE"),                  # invalid readmitted value
        make_bad("99900010", readmitted=""),                       # empty readmitted value
    ]

    with target_csv.open("w", encoding="utf-8", newline="") as fout:
        writer = csv.DictWriter(fout, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(first_1000)
        writer.writerows(error_rows)

    print(
        f"Wrote {target_csv.name}: {len(first_1000)} real rows + {len(error_rows)} error rows = {len(first_1000) + len(error_rows)} total"
    )


def create_clean_samples(
    source_csv: Path,
    sections: dict[str, dict[int, str]],
    limit: int = 100,
) -> None:
    """Create 100 clean MySQL CSV rows & MongoDB JSON docs matching docs/data_contract.md."""
    mysql_rows = []
    mongo_docs = []

    with source_csv.open("r", encoding="utf-8", newline="") as fin:
        reader = csv.DictReader(fin)
        for row in reader:
            if row["gender"] == "Unknown/Invalid":
                continue
            if row["discharge_disposition_id"] in EXPIRED_DISCHARGE_IDS:
                continue

            cleaned = dict(row)
            for col in MISSING_Q_COLS:
                if cleaned[col] in ("?", "", "NULL"):
                    cleaned[col] = "Unknown"

            for lab_col in ("max_glu_serum", "A1Cresult"):
                if cleaned[lab_col] in ("None", "?", ""):
                    cleaned[lab_col] = "Not Tested"

            adm_id = int(cleaned["admission_type_id"])
            dis_id = int(cleaned["discharge_disposition_id"])
            src_id = int(cleaned["admission_source_id"])

            mysql_record = {
                "encounter_id": int(cleaned["encounter_id"]),
                "patient_nbr": int(cleaned["patient_nbr"]),
                "race": cleaned["race"],
                "gender": cleaned["gender"],
                "age": cleaned["age"],
                "admission_type_id": adm_id,
                "admission_type_desc": sections["admission_type_id"].get(adm_id, "Unknown"),
                "discharge_disposition_id": dis_id,
                "discharge_disposition_desc": sections["discharge_disposition_id"].get(dis_id, "Unknown"),
                "admission_source_id": src_id,
                "admission_source_desc": sections["admission_source_id"].get(src_id, "Unknown"),
                "time_in_hospital": int(cleaned["time_in_hospital"]),
                "payer_code": cleaned["payer_code"],
                "medical_specialty": cleaned["medical_specialty"],
                "num_lab_procedures": int(cleaned["num_lab_procedures"]),
                "num_procedures": int(cleaned["num_procedures"]),
                "num_medications": int(cleaned["num_medications"]),
                "number_outpatient": int(cleaned["number_outpatient"]),
                "number_emergency": int(cleaned["number_emergency"]),
                "number_inpatient": int(cleaned["number_inpatient"]),
                "diag_1": cleaned["diag_1"],
                "diag_2": cleaned["diag_2"],
                "diag_3": cleaned["diag_3"],
                "number_diagnoses": int(cleaned["number_diagnoses"]),
                "readmitted": cleaned["readmitted"],
            }
            mysql_rows.append(mysql_record)

            mongo_doc = {
                "encounter_id": int(cleaned["encounter_id"]),
                "patient_nbr": int(cleaned["patient_nbr"]),
                "age": cleaned["age"],
                "gender": cleaned["gender"],
                "max_glu_serum": cleaned["max_glu_serum"],
                "A1Cresult": cleaned["A1Cresult"],
                "change": cleaned["change"],
                "diabetesMed": cleaned["diabetesMed"],
                "readmitted": cleaned["readmitted"],
            }
            for med_col in MEDICATION_COLUMNS:
                mongo_doc[med_col] = cleaned[med_col]
            mongo_docs.append(mongo_doc)

            if len(mysql_rows) >= limit:
                break

    mysql_out = SAMPLES_DIR / "sample_clean_mysql.csv"
    with mysql_out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=MYSQL_COLUMNS)
        writer.writeheader()
        writer.writerows(mysql_rows)

    mongo_out = SAMPLES_DIR / "sample_clean_mongodb.json"
    with mongo_out.open("w", encoding="utf-8") as f:
        json.dump(mongo_docs, f, indent=2, ensure_ascii=False)

    print(f"Wrote {mysql_out.name}: {len(mysql_rows)} rows ({len(MYSQL_COLUMNS)} cols)")
    print(f"Wrote {mongo_out.name}: {len(mongo_docs)} docs ({len(mongo_docs[0])} fields)")


def main() -> None:
    sections = parse_ids_mapping(DATASET_DIR / "IDS_mapping.csv")
    write_lookup_jsons(sections)
    create_error_test_csv(
        DATASET_DIR / "diabetic_data.csv",
        DATASET_DIR / "diabetic_data_with_errors.csv",
    )
    create_clean_samples(DATASET_DIR / "diabetic_data.csv", sections, limit=100)


if __name__ == "__main__":
    main()
