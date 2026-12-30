"""Pemeriksaan data dan komponen yang dipakai antarmuka."""
from app_ui import MENU
from config import NAMA_PERAN
from fitur import buat_fitur, ringkas_churn
from halaman_pemilik import DIMENSI, tabel_hasil
from impor_csv import baca_csv


def cek(nama, kondisi):
    print(f"[{'LULUS' if kondisi else 'GAGAL'}] {nama}")
    return bool(kondisi)


def uji_ui():
    data = baca_csv()
    fitur = buat_fitur(data)
    ringkas = ringkas_churn(fitur, DIMENSI["Negara"])
    contoh = data.head(2).copy().assign(peluang=[0.2, 0.8], prediksi=[0, 1])
    tampil = tabel_hasil(contoh)
    return [
        cek("Menu tersedia untuk setiap peran", set(MENU) == set(NAMA_PERAN)),
        cek("Judul menu tersedia", all(len(menu) > 0 for menu in MENU.values())),
        cek("Dimensi tersedia", all(kolom in fitur for kolom in DIMENSI.values())),
        cek("Ringkasan mencakup seluruh nasabah", int(ringkas.Jumlah.sum()) == len(data)),
        cek("Tabel klasifikasi siap ditampilkan", {"ID Nasabah", "Peluang Churn", "Kecocokan"}.issubset(tampil.columns)),
    ]


if __name__ == "__main__":
    hasil = uji_ui()
    print(f"{sum(hasil)}/{len(hasil)} uji lulus")
    raise SystemExit(0 if all(hasil) else 1)
