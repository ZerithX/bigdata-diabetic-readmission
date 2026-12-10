# Business Recommendations

Dokumen ini memuat rancangan rekomendasi bisnis berdasarkan analisis
data hospital readmission. Rekomendasi di bawah masih bersifat sementara
dan akan diperbarui menggunakan hasil agregasi MySQL dan MongoDB.

## 1. Pemantauan Readmission Berdasarkan Kelompok Usia

**Analisis yang diperlukan**

Menganalisis jumlah dan distribusi pasien berdasarkan kelompok usia
serta kategori readmission (`NO`, `>30`, dan `<30`) menggunakan tabel
`patient_encounters`.

**Rancangan rekomendasi**

Rumah sakit dapat mempertimbangkan program edukasi dan pemantauan
lanjutan bagi kelompok usia yang menunjukkan proporsi readmission
relatif lebih tinggi. Bentuk tindak lanjut dapat disesuaikan dengan
kebutuhan pasien dan hasil evaluasi tenaga kesehatan.

**Data pendukung**

-   Jumlah pasien pada setiap kelompok usia.
-   Jumlah dan proporsi kategori readmission pada setiap kelompok usia.

**Dampak yang diharapkan**

Rumah sakit memperoleh dasar untuk menentukan kelompok pasien yang perlu
mendapat perhatian lebih dalam perencanaan edukasi dan tindak lanjut
setelah pasien pulang.

## 2. Evaluasi Pemantauan Penggunaan Obat Diabetes

**Analisis yang diperlukan**

Membandingkan distribusi kategori readmission berdasarkan penggunaan
obat diabetes (`diabetesMed`) dan insulin (`insulin`) pada collection
`patient_medication_profiles`.

**Rancangan rekomendasi**

Rumah sakit dapat mengevaluasi proses edukasi pasien mengenai penggunaan
obat serta pemantauan terapi setelah pasien pulang. Evaluasi perlu
mempertimbangkan kondisi klinis dan keputusan tenaga kesehatan, bukan
hanya kategori obat yang tercatat.

**Data pendukung**

-   Jumlah pasien berdasarkan kategori `diabetesMed` dan `readmitted`.
-   Jumlah pasien berdasarkan kategori `insulin` dan `readmitted`.
-   Proporsi setiap kategori readmission pada kelompok penggunaan obat.

**Dampak yang diharapkan**

Rumah sakit memperoleh gambaran pola readmission pada kelompok pasien
dengan kategori penggunaan obat yang berbeda, sebagai bahan evaluasi
edukasi dan tindak lanjut terapi.

## 3. Evaluasi Pemanfaatan Layanan Rumah Sakit

**Analisis yang diperlukan**

Membandingkan rata-rata lama rawat inap (`time_in_hospital`), jumlah
prosedur laboratorium (`num_lab_procedures`), dan jumlah obat
(`num_medications`) berdasarkan kategori readmission pada tabel
`patient_encounters`.

**Rancangan rekomendasi**

Rumah sakit dapat meninjau pola pemanfaatan layanan dan kebutuhan tindak
lanjut pasien berdasarkan perbedaan karakteristik perawatan yang
ditemukan. Hasil ini dapat menjadi bahan evaluasi lebih lanjut oleh
pihak terkait dalam merencanakan layanan dan proses pemulangan pasien.

**Data pendukung**

-   Rata-rata `time_in_hospital` berdasarkan kategori readmission.
-   Rata-rata `num_lab_procedures` berdasarkan kategori readmission.
-   Rata-rata `num_medications` berdasarkan kategori readmission.

**Dampak yang diharapkan**

Rumah sakit memperoleh gambaran awal mengenai pola pemanfaatan layanan
pada kelompok pasien dengan status readmission yang berbeda, sehingga
evaluasi layanan dapat diarahkan berdasarkan data.

## Catatan Penyelesaian

Ketiga rekomendasi ini masih berupa rancangan awal. Sebelum digunakan
sebagai rekomendasi final:

1.  Lengkapi setiap bagian dengan hasil agregasi MySQL dan MongoDB yang
    telah dijalankan pada data hasil ETL.
2.  Cantumkan jumlah, persentase, atau nilai rata-rata aktual sebagai
    bukti pendukung.
3.  Sesuaikan isi rekomendasi dengan temuan yang benar-benar muncul dari
    data.
4.  Pertahankan kategori readmission `NO`, `>30`, dan `<30` secara
    terpisah.
5.  Hindari menyimpulkan hubungan sebab-akibat. Indikator lama rawat
    inap, prosedur laboratorium, dan jumlah obat merupakan gambaran
    pemanfaatan layanan, bukan pengukuran langsung efisiensi rumah
    sakit.
