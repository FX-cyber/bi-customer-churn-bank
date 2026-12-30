import importlib
import pandas as pd
import streamlit as st
import auth
import db
from config import NAMA_PERAN
from fitur import sidik_data
from impor_csv import baca_csv, impor_csv
from util import butuh, kilas, tampil_kilas


def dashboard():
    butuh("admin")
    st.header("Dashboard Admin")
    tampil_kilas()
    data = db.baca_nasabah()
    metrik = db.query("SELECT * FROM evaluasi_model")
    log = db.query("SELECT * FROM log_refresh")
    a, b, c = st.columns(3)
    a.metric("Data nasabah", f"{len(data):,}".replace(",", "."))
    b.metric("Model tersedia", len(metrik))
    c.metric("Pengguna aktif", int(db.query("SELECT COUNT(*) AS n FROM pengguna WHERE aktif=1").iloc[0]["n"]))
    if not log.empty:
        st.caption(f"Pembaruan terakhir: {log.iloc[-1]['waktu']}")
        if log.iloc[-1]["sidik_data"] != sidik_data(data):
            st.warning("Dataset berubah. Jalankan pelatihan model.")
    else:
        st.info("Hasil model belum tersedia. Buka Kelola Model untuk menjalankan pelatihan.")


def dataset():
    butuh("admin")
    st.header("Kelola Dataset")
    tampil_kilas()
    data = db.baca_nasabah()
    st.caption(f"Dataset aktif: {len(data):,} nasabah".replace(",", "."))
    st.dataframe(data, use_container_width=True, hide_index=True)
    unggahan = st.file_uploader("Pilih CSV nasabah", type=["csv"])
    if unggahan is None:
        return
    isi = unggahan.getvalue()
    try:
        baru = baca_csv(isi)
    except (ValueError, TypeError, pd.errors.ParserError) as e:
        st.error(f"CSV tidak dapat digunakan. {e}")
        return
    st.success(f"CSV valid: {len(baru):,} nasabah.".replace(",", "."))
    st.dataframe(baru.head(20), use_container_width=True, hide_index=True)
    st.warning("Impor mengganti dataset aktif dan menghapus hasil klasifikasi sebelumnya.")
    if st.button("Impor dataset"):
        impor_csv(isi)
        kilas("Dataset diimpor. Jalankan pelatihan model untuk memperbarui hasil.")
        st.rerun()


def model():
    butuh("admin")
    st.header("Kelola Model")
    tampil_kilas()
    metrik = db.query("SELECT * FROM evaluasi_model ORDER BY f1 DESC")
    if metrik.empty:
        st.info("Belum ada evaluasi model.")
    else:
        st.dataframe(metrik, use_container_width=True, hide_index=True)
    if st.button("Latih dan perbarui semua model"):
        try:
            with st.spinner("Melatih dan mengklasifikasikan nasabah..."):
                importlib.import_module("2_latih_model").latih_model()
                jumlah = importlib.import_module("3_refresh").refresh()
            kilas(f"Pelatihan selesai. {jumlah:,} hasil klasifikasi diperbarui.")
            st.rerun()
        except ValueError as e:
            st.error(str(e))


def pengguna():
    user = butuh("admin")
    st.header("Kelola Pengguna")
    tampil_kilas()
    data = db.query("SELECT id, username, nama, peran, aktif FROM pengguna ORDER BY peran, username")
    tampil = data.copy()
    tampil["peran"] = tampil.peran.map(NAMA_PERAN)
    tampil["aktif"] = tampil.aktif.map({1: "Aktif", 0: "Nonaktif"})
    st.dataframe(tampil, use_container_width=True, hide_index=True)
    tambah, atur = st.tabs(["Tambah pengguna", "Atur akun"])
    with tambah, st.form("form_tambah"):
        username = st.text_input("Username")
        nama = st.text_input("Nama lengkap")
        sandi = st.text_input("Kata sandi awal", type="password")
        peran = st.selectbox("Peran", list(NAMA_PERAN), format_func=NAMA_PERAN.get)
        if st.form_submit_button("Tambah"):
            try:
                auth.tambah_pengguna(username, nama, sandi, peran)
                kilas("Pengguna ditambahkan.")
                st.rerun()
            except ValueError as e:
                st.error(str(e))
    with atur, st.form("form_atur"):
        id_ = st.selectbox("Pengguna", data.id, format_func=lambda i: data.set_index("id").loc[i, "username"])
        aktif = st.radio("Status akun", ["Aktif", "Nonaktif"], horizontal=True)
        if st.form_submit_button("Simpan"):
            if int(id_) == user["id"] and aktif == "Nonaktif":
                st.error("Akun yang sedang digunakan tidak dapat dinonaktifkan.")
            else:
                db.jalankan("UPDATE pengguna SET aktif=? WHERE id=?", (int(aktif == "Aktif"), int(id_)))
                kilas("Status akun diperbarui.")
                st.rerun()
