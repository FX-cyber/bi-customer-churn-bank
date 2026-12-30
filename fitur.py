import hashlib
import pandas as pd
from config import KOLOM_DATA


def buat_fitur(data):
    data = data.copy()
    data["Kelompok Usia"] = pd.cut(data.age, [-1, 30, 40, 50, 60, float("inf")],
                                  labels=["0-30", "31-40", "41-50", "51-60", "61+"])
    data["Kelompok Skor"] = pd.cut(data.credit_score, [-float("inf"), 579, 669, 739, 799, float("inf")],
                                   labels=["<580", "580-669", "670-739", "740-799", "800+"])
    data["Kelompok Saldo"] = pd.cut(data.balance, [-float("inf"), 0, 50000, 100000, 150000, float("inf")],
                                    labels=["0", "1-50 rb", "50-100 rb", "100-150 rb", ">150 rb"])
    data["Kelompok Gaji"] = pd.cut(data.estimated_salary, [-float("inf"), 50000, 100000, 150000, float("inf")],
                                   labels=["Sampai 50 rb", "50-100 rb", "100-150 rb", ">150 rb"])
    data["Kartu Kredit"] = data.credit_card.map({0: "Tidak punya", 1: "Punya"})
    data["Keanggotaan Aktif"] = data.active_member.map({0: "Tidak aktif", 1: "Aktif"})
    return data


def ringkas_churn(data, kolom):
    hasil = data.groupby(kolom, observed=True, dropna=False).agg(
        Jumlah=("churn", "size"), Churn=("churn", "sum")).reset_index()
    hasil["Bertahan"] = hasil.Jumlah - hasil.Churn
    hasil["Tingkat Churn (%)"] = (hasil.Churn / hasil.Jumlah * 100).round(2)
    return hasil


def sidik_data(data):
    isi = data[KOLOM_DATA].sort_values("customer_id").to_csv(index=False).encode("utf-8")
    return hashlib.sha256(isi).hexdigest()
