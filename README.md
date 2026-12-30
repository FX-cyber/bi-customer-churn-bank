# BI Customer Churn Bank

Aplikasi Streamlit untuk analisis churn nasabah bank, klasifikasi, dan pemantauan hasil oleh Management, CRM, serta Admin.

## Dashboard web GitHub Pages

Versi web tersedia di https://fx-cyber.github.io/bi-customer-churn-bank/ dan dapat dibuka langsung di browser. Versi ini menampilkan ringkasan model yang sudah dihitung dari project Python. Pilihan Management, CRM, dan Admin mengubah tampilan demo. Prediksi per nasabah, pengelolaan akun, dan pelatihan model tersedia pada aplikasi Python lengkap.

Setelah melatih ulang model dan menjalankan `3_refresh.py`, perbarui `web_data.json` dengan `python buat_data_web.py` sebelum menerbitkan ulang halaman web. Impor CSV pada versi web hanya berlaku untuk tab browser yang sedang dibuka.

## Buka melalui GitHub Codespaces

[Jalankan BI Customer Churn Bank](https://codespaces.new/FX-cyber/bi-customer-churn-bank?quickstart=1)

Masuk ke GitHub, lalu buat atau lanjutkan Codespace. Dependensi dipasang dan Streamlit dijalankan otomatis. Saat port 8501 tersedia, buka melalui pemberitahuan browser atau tab Ports. Pelatihan awal membutuhkan waktu. Codespaces menggunakan kuota akun GitHub dan setiap pengguna membuka lingkungan sendiri.

## Persiapan

Jalankan dari folder project dengan Python 3.10 atau lebih baru.

```powershell
python -m pip install -r requirements.txt
python 1_buat_database.py
python 2_latih_model.py
python 3_refresh.py
python 7_setup_ui.py
python -m streamlit run app_ui.py
```

Halaman masuk tersedia melalui aplikasi tersebut. `4_dashboard.py` juga dapat dijalankan dengan `python -m streamlit run 4_dashboard.py` dan membuka aplikasi yang sama.

## Akun demo

| Peran | Username | Kata sandi |
| --- | --- | --- |
| Management | management | management123 |
| CRM | crmteam | crm123 |
| Admin | admin | admin123 |

Akun demo dibuat saat tabel pengguna masih kosong. Nama peran yang tersimpan mengikuti nama internal project lama, yaitu `pemilik` untuk Management dan `pelanggan` untuk CRM. Nama yang tampil di antarmuka mengikuti tabel di atas. Akun yang sudah ada tetap digunakan saat setup dijalankan kembali. Akun demo ditujukan untuk praktikum.

## Halaman

- Management memiliki Dashboard Churn, Analisis Nasabah, Prediksi Churn, dan Laporan.
- CRM memiliki Dashboard CRM, Daftar Nasabah, Risiko Churn, Analisis Segmen, dan Ekspor Data. Daftar risiko dapat diurutkan menurut peluang churn dan disaring berdasarkan batas yang dipilih.
- Admin memiliki Dashboard Admin, Kelola Dataset, Kelola Model, dan Kelola Pengguna.

## Dataset dan model

Isi `dataset_penjualan.csv` telah diganti dengan data Bank Customer Churn Prediction. Nama file lama dipertahankan agar susunan project tetap sama. Dataset memuat `customer_id`, `credit_score`, `country`, `gender`, `age`, `tenure`, `balance`, `products_number`, `credit_card`, `active_member`, `estimated_salary`, dan `churn`. Nilai churn 1 berarti churn, sedangkan 0 berarti bertahan.

Random Forest, Logistic Regression, dan Gaussian Naive Bayes dievaluasi pada 25% data uji dengan pembagian stratifikasi. Akurasi, presisi, sensitivitas, dan F1 dihitung untuk kelas churn. Setelah evaluasi, model dilatih ulang pada seluruh dataset untuk menghasilkan klasifikasi dan peluang pada tabel. Peluang tersebut berasal dari data pelatihan sehingga tidak mengukur kinerja pada nasabah baru.

Impor dari halaman Admin mengganti dataset aktif di database dan menghapus hasil klasifikasi lama. Setelah impor, jalankan pelatihan di Kelola Model. CSV bawaan di folder project tetap menjadi sumber untuk impor lewat perintah berikut.

```powershell
python impor_csv.py
python 2_latih_model.py
python 3_refresh.py
```

Untuk menambahkan nasabah dari CSV lain dengan kolom yang sama dan ID baru, jalankan perintah berikut, lalu latih ulang model.

```powershell
python tambah_data.py "nasabah_baru.csv"
python 2_latih_model.py
python 3_refresh.py
```

## Pembaruan dan pengujian

```powershell
python 5_penjadwal.py --once
python 6_uji_integrasi.py
python uji_ui.py
```

Tanpa `--once`, penjadwal memeriksa perubahan data setiap 60 detik dan melatih ulang model jika diperlukan. Hentikan dengan Ctrl+C. Database dan model disimpan sebagai `bi_penjualan.db` dan `model_penjualan.joblib` sesuai nama internal project sebelumnya.

## Susunan file

Skrip bernomor mengatur database, pelatihan, klasifikasi, aplikasi, penjadwalan, pengujian integrasi, dan persiapan UI. `app_ui.py` mengatur halaman masuk serta navbar. `halaman_pemilik.py`, `halaman_pelanggan.py`, dan `halaman_admin.py` berisi halaman tiap peran. Modul lainnya menangani konfigurasi, data, fitur analisis, akun, dan komponen tampilan.

## Hosting melalui GitHub dan Streamlit Community Cloud

GitHub menyimpan kode dan CSV project. Streamlit Community Cloud menjalankan aplikasi Python.

1. Unggah file project ke repository GitHub. File database, model, dan cache lokal dikecualikan oleh `.gitignore`.
2. Buka [Streamlit Community Cloud](https://share.streamlit.io/) dan hubungkan akun GitHub.
3. Pilih **Create app**, repository, branch, dan file `app_ui.py`.
4. Pilih **Deploy**. Saat pertama dijalankan, aplikasi menyiapkan database, akun demo, dan model dari CSV. Proses awal memerlukan waktu untuk pelatihan.

Penyimpanan lokal Community Cloud tidak dijamin permanen. Perubahan dataset, akun, dan hasil pelatihan melalui aplikasi dapat hilang saat penyimpanan direset. Gunakan aplikasi ini untuk demo praktikum dengan data yang boleh dipublikasikan.

Panduan resmi tersedia di [dokumentasi deployment Streamlit](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).
