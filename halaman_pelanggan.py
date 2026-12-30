import streamlit as st
import db
from halaman_pemilik import (angka, analisis_dimensi, pilihan_model, ringkasan_nasabah,
                            tabel_hasil, unduh_tabel)
from util import butuh


def dashboard():
    butuh("pelanggan")
    st.header("Dashboard CRM")
    data = db.baca_nasabah()
    ringkasan_nasabah(data)
    model, _ = pilihan_model()
    if model:
        hasil = db.baca_hasil(model)
        st.metric("Prediksi churn", angka(int(hasil.prediksi.sum())))
        st.caption("Prediksi dihitung untuk seluruh dataset aktif.")


def pilih_nasabah(judul, prioritas=False, ekspor=False):
    butuh("pelanggan")
    st.header(judul)
    model, _ = pilihan_model()
    if not model:
        return
    hasil = db.baca_hasil(model)
    if hasil.empty:
        st.info("Hasil klasifikasi belum tersedia.")
        return
    kiri, kanan = st.columns(2)
    cari = kiri.text_input("Cari ID nasabah")
    negara = kanan.selectbox("Negara", ["Semua", *sorted(hasil.country.unique())])
    if negara != "Semua":
        hasil = hasil[hasil.country == negara]
    if cari.strip():
        hasil = hasil[hasil.customer_id.astype(str).str.contains(cari.strip(), regex=False)]
    if prioritas:
        batas = st.slider("Batas minimum peluang churn (%)", 0, 100, 50) / 100
        hasil = hasil[hasil.peluang >= batas].sort_values("peluang", ascending=False)
        st.caption("Urutan prioritas berdasarkan peluang model. Batas dapat disesuaikan.")
    if hasil.empty:
        st.info("Tidak ada nasabah yang sesuai filter.")
        return
    tampil = tabel_hasil(hasil)
    st.caption(f"{angka(len(tampil))} nasabah sesuai filter")
    if ekspor or prioritas:
        unduh_tabel(tampil, "nasabah_crm.csv")
    st.dataframe(tampil, use_container_width=True, hide_index=True,
                 column_config={"Peluang Churn": st.column_config.ProgressColumn(
                     "Peluang Churn", min_value=0, max_value=1, format="%.2f")})


def daftar():
    pilih_nasabah("Daftar Nasabah")


def risiko():
    pilih_nasabah("Risiko Churn", prioritas=True)


def segmen():
    butuh("pelanggan")
    st.header("Analisis Segmen")
    analisis_dimensi(db.baca_nasabah())


def ekspor():
    pilih_nasabah("Ekspor Data", ekspor=True)
