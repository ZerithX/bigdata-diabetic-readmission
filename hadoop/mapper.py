
import sys
import json

# Membaca data JSONL dari input
for line in sys.stdin:
    try:
        record = json.loads(line)

        # Mengambil atribut yang diperlukan
        age = record.get("age")
        readmitted = record.get("readmitted")

        # Validasi data
        if not age or readmitted not in ["NO", ">30", "<30"]:
            continue

        # Menghasilkan key dan value
        key = f"{age}|{readmitted}"
        print(f"{key}\t1")

    except (json.JSONDecodeError, TypeError):
        continue