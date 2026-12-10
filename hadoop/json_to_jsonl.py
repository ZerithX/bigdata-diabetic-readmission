import json
from pathlib import Path

# Menentukan lokasi folder project
project_dir = Path(__file__).resolve().parent.parent

# Lokasi file JSON sumber
input_file = project_dir / "dataset" / "samples" / "sample_clean_mongodb.json"

# Lokasi file JSONL hasil konversi
output_dir = Path(__file__).resolve().parent / "output"
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "patient_data.jsonl"

# Membaca JSON Array
with input_file.open("r", encoding="utf-8") as file:
    data = json.load(file)

# Mengubah JSON Array menjadi JSON Lines
with output_file.open("w", encoding="utf-8") as file:
    for record in data:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")

print("Konversi berhasil!")
print("Jumlah dokumen:", len(data))
print("File output:", output_file)