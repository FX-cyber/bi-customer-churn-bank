from io import BytesIO
import numpy as np
import pandas as pd
import db
from config import ANGKA, DATASET, KOLOM_DATA


def periksa_data(data):
    kurang = [kolom for kolom in KOLOM_DATA if kolom not in data.columns]
    if kurang:
        raise ValueError("Kolom wajib belum tersedia: " + ", ".join(kurang))
    data = data[KOLOM_DATA].copy()
    if data.empty or data.isna().any().any():
        raise ValueError("Data kosong atau memiliki nilai kosong.")
    for kolom in ["customer_id", *ANGKA, "churn"]:
        data[kolom] = pd.to_numeric(data[kolom], errors="raise")
        if not np.isfinite(data[kolom]).all():
            raise ValueError(f"Nilai {kolom} harus berupa angka hingga.")
    bulat = ["customer_id", "credit_score", "age", "tenure", "products_number",
             "credit_card", "active_member", "churn"]
    for kolom in bulat:
        if not (data[kolom] % 1 == 0).all():
            raise ValueError(f"Kolom {kolom} harus berupa bilangan bulat.")
        data[kolom] = data[kolom].astype("int64")
    for kolom in ["credit_card", "active_member", "churn"]:
        if not data[kolom].isin([0, 1]).all():
            raise ValueError(f"Kolom {kolom} harus berisi 0 atau 1.")
    for kolom in ["country", "gender"]:
        data[kolom] = data[kolom].astype(str).str.strip()
        if data[kolom].eq("").any():
            raise ValueError(f"Kolom {kolom} tidak boleh kosong.")
    if data.customer_id.duplicated().any():
        raise ValueError("ID nasabah harus unik.")
    if (data[["age", "tenure", "balance", "products_number", "estimated_salary"]] < 0).any().any():
        raise ValueError("Usia, masa nasabah, saldo, produk, dan gaji tidak boleh negatif.")
    return data


def baca_csv(sumber=DATASET):
    if isinstance(sumber, bytes):
        sumber = BytesIO(sumber)
    return periksa_data(pd.read_csv(sumber))


def impor_csv(sumber=DATASET):
    data = baca_csv(sumber)
    db.simpan_nasabah(data)
    return len(data)


if __name__ == "__main__":
    db.buat_tabel()
    print(f"Diimpor {impor_csv():,} nasabah.")
