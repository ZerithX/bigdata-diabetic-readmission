# Business Recommendations

Dokumen ini memuat rekomendasi bisnis berdasarkan hasil analisis terhadap 100.111 data _encounter_ pasien dari dataset hospital readmission. Analisis dilakukan menggunakan MySQL dan MongoDB untuk mengidentifikasi pola readmission berdasarkan kelompok usia, penggunaan obat diabetes, serta indikator pemanfaatan layanan rumah sakit.

## 1. Pemantauan Readmission Berdasarkan Kelompok Usia

**Hasil Analisis**

Berdasarkan agregasi MySQL pada tabel `patient_encounters`, kelompok usia 80–90 tahun memiliki proporsi readmission tertinggi, yaitu sekitar 49,69%, disusul kelompok usia 70–80 tahun sebesar 49,08%.

Pada kelompok usia 80–90 tahun terdapat 2.078 encounter dengan kategori readmission kurang dari 30 hari (`<30`), sedangkan kelompok usia 70–80 tahun memiliki 3.069 encounter dengan kategori yang sama.

**Rekomendasi Bisnis**

Rumah sakit disarankan meningkatkan pemantauan pasien lansia setelah menjalani rawat inap, terutama pada kelompok usia 70–90 tahun. Bentuk tindak lanjut dapat berupa penjadwalan kontrol setelah pasien pulang, pemberian edukasi perawatan di rumah, serta komunikasi berkala dengan pasien atau keluarga.

**Data Pendukung**

- Kelompok usia 80–90 tahun: 49,69% readmission (`>30` dan `<30`).
- Kelompok usia 70–80 tahun: 49,08% readmission (`>30` dan `<30`).
- Jumlah encounter kategori `<30` pada usia 80–90 tahun: 2.078.
- Jumlah encounter kategori `<30` pada usia 70–80 tahun: 3.069.

**Dampak yang Diharapkan**

Rumah sakit memperoleh dasar untuk menentukan prioritas pemantauan pasien lansia dan menyusun program tindak lanjut setelah rawat inap sesuai dengan kebutuhan pasien.

## 2. Evaluasi Pemantauan Penggunaan Obat Diabetes

**Hasil Analisis**

Berdasarkan agregasi MongoDB pada collection `patient_medication_profiles`, terdapat perbedaan proporsi readmission berdasarkan kategori penggunaan obat diabetes dan insulin.

Pada kategori penggunaan insulin, encounter dengan status `Down` memiliki proporsi readmission sebesar 53,70%, sedangkan status `Up` sebesar 52,58%. Angka tersebut lebih tinggi dibandingkan status `Steady` sebesar 45,88% dan `No` sebesar 44,36%.

Selain itu, encounter dengan status penggunaan obat diabetes (`diabetesMed = Yes`) memiliki proporsi readmission sebesar 48,44%, sedangkan status `No` sebesar 41,47%.

**Rekomendasi Bisnis**

Rumah sakit disarankan memperkuat evaluasi penggunaan obat diabetes, khususnya pada pasien yang mengalami perubahan dosis insulin. Upaya yang dapat dilakukan meliputi pemeriksaan kesesuaian terapi, rekonsiliasi obat, pemantauan kondisi pasien, serta pemberian edukasi mengenai penggunaan obat sebelum pasien dipulangkan.

**Data Pendukung**

- `diabetesMed = Yes`: 48,44% readmission.
- `diabetesMed = No`: 41,47% readmission.
- `insulin = Down`: 53,70% readmission.
- `insulin = Up`: 52,58% readmission.
- `insulin = Steady`: 45,88% readmission.
- `insulin = No`: 44,36% readmission.

**Dampak yang Diharapkan**

Rumah sakit memperoleh gambaran pola readmission berdasarkan kategori penggunaan obat diabetes sebagai bahan evaluasi edukasi pasien, pengelolaan terapi, dan tindak lanjut pengobatan setelah pasien pulang.

## 3. Evaluasi Pemanfaatan Layanan Rumah Sakit

**Hasil Analisis**

Berdasarkan agregasi MySQL pada tabel `patient_encounters`, terdapat perbedaan rata-rata indikator pemanfaatan layanan berdasarkan kategori readmission.

Encounter dengan kategori readmission kurang dari 30 hari (`<30`) memiliki rata-rata lama rawat inap sebesar 4,77 hari, jumlah prosedur laboratorium sebanyak 44,23, dan jumlah obat sebanyak 16,90.

Sementara itu, encounter tanpa readmission (`NO`) memiliki rata-rata lama rawat inap sebesar 4,24 hari, jumlah prosedur laboratorium sebanyak 42,07, dan jumlah obat sebanyak 15,58. Adapun encounter dengan kategori readmission lebih dari 30 hari (`>30`) memiliki rata-rata lama rawat inap 4,50 hari, jumlah prosedur laboratorium 43,84, dan jumlah obat 16,28.

**Rekomendasi Bisnis**

Rumah sakit disarankan mengevaluasi perencanaan perawatan dan proses pemulangan pasien, terutama pada pasien dengan kebutuhan pemeriksaan dan penggunaan obat yang lebih tinggi. Evaluasi dapat dilakukan melalui koordinasi antar tenaga medis, peninjauan kesiapan pasien sebelum dipulangkan, serta penyusunan rencana perawatan lanjutan sesuai kebutuhan pasien.

**Data Pendukung**

- Rata-rata `time_in_hospital`:
  - `<30`: 4,77 hari.
  - `>30`: 4,50 hari.
  - `NO`: 4,24 hari.
- Rata-rata `num_lab_procedures`:
  - `<30`: 44,23.
  - `>30`: 43,84.
  - `NO`: 42,07.
- Rata-rata `num_medications`:
  - `<30`: 16,90.
  - `>30`: 16,28.
  - `NO`: 15,58.

**Dampak yang Diharapkan**

Rumah sakit memperoleh gambaran mengenai pola pemanfaatan layanan pada kelompok pasien dengan status readmission berbeda. Informasi ini dapat digunakan sebagai bahan evaluasi dalam perencanaan perawatan dan peningkatan kualitas proses pemulangan pasien.

## Catatan dan Batasan Analisis

1. Analisis menggunakan 100.111 data encounter hasil ETL.
2. Satu pasien dapat memiliki lebih dari satu encounter, sehingga jumlah encounter tidak sama dengan jumlah pasien unik.
3. Kategori readmission (`NO`, `>30`, dan `<30`) tetap dianalisis secara terpisah.
4. Persentase readmission dihitung dari jumlah encounter kategori `>30` dan `<30` dibagi total encounter pada kelompok terkait.
5. Perbandingan jumlah absolut perlu mempertimbangkan ukuran masing-masing kelompok.
6. LOS, jumlah prosedur laboratorium, dan jumlah obat merupakan indikator pemanfaatan layanan, bukan pengukuran langsung efisiensi rumah sakit.
7. Hasil analisis bersifat deskriptif dan tidak dapat digunakan untuk menyimpulkan hubungan sebab-akibat.
