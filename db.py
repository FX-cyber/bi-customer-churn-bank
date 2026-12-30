import sqlite3
from contextlib import closing
import pandas as pd
from config import DB, KOLOM_DATA


def koneksi():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def query(sql, params=()):
    with closing(koneksi()) as con:
        return pd.read_sql(sql, con, params=params)


def jalankan(sql, params=()):
    with closing(koneksi()) as con, con:
        return con.execute(sql, params).rowcount


def buat_tabel():
    with closing(koneksi()) as con, con:
        con.executescript("""
            CREATE TABLE IF NOT EXISTS nasabah (
                customer_id INTEGER PRIMARY KEY, credit_score INTEGER NOT NULL,
                country TEXT NOT NULL, gender TEXT NOT NULL, age INTEGER NOT NULL,
                tenure INTEGER NOT NULL, balance REAL NOT NULL, products_number INTEGER NOT NULL,
                credit_card INTEGER NOT NULL, active_member INTEGER NOT NULL,
                estimated_salary REAL NOT NULL, churn INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS hasil_klasifikasi (
                customer_id INTEGER NOT NULL, model TEXT NOT NULL, peluang REAL NOT NULL,
                prediksi INTEGER NOT NULL, PRIMARY KEY (customer_id, model),
                FOREIGN KEY (customer_id) REFERENCES nasabah(customer_id));
            CREATE TABLE IF NOT EXISTS evaluasi_model (
                model TEXT PRIMARY KEY, akurasi REAL NOT NULL, presisi REAL NOT NULL,
                sensitivitas REAL NOT NULL, f1 REAL NOT NULL);
            CREATE TABLE IF NOT EXISTS log_refresh (
                waktu TEXT NOT NULL, sidik_data TEXT NOT NULL, jumlah_nasabah INTEGER NOT NULL);
        """)


def baca_nasabah():
    return query("SELECT * FROM nasabah ORDER BY customer_id")


def simpan_nasabah(data):
    kolom = ", ".join(KOLOM_DATA)
    tanda = ", ".join("?" for _ in KOLOM_DATA)
    with closing(koneksi()) as con, con:
        con.execute("DELETE FROM hasil_klasifikasi")
        con.execute("DELETE FROM evaluasi_model")
        con.execute("DELETE FROM log_refresh")
        con.execute("DELETE FROM nasabah")
        con.executemany(f"INSERT INTO nasabah ({kolom}) VALUES ({tanda})",
                        data[KOLOM_DATA].itertuples(index=False, name=None))


def baca_hasil(model):
    return query("""SELECT n.*, h.peluang, h.prediksi FROM nasabah n
                    JOIN hasil_klasifikasi h ON n.customer_id = h.customer_id
                    WHERE h.model = ? ORDER BY h.peluang DESC, n.customer_id""", (model,))
