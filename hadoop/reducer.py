
import sys

current_key = None
total = 0

# Membaca hasil Mapper yang sudah diurutkan
for line in sys.stdin:
    try:
        key, value = line.strip().split("\t")
        value = int(value)

        if current_key == key:
            total += value
        else:
            # Menampilkan hasil kelompok sebelumnya
            if current_key is not None:
                print(f"{current_key}\t{total}")

            current_key = key
            total = value

    except (ValueError, IndexError):
        continue

# Menampilkan kelompok terakhir
if current_key is not None:
    print(f"{current_key}\t{total}")