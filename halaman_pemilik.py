import pandas as pd
import plotly.express as px
import streamlit as st
import db
from fitur import buat_fitur, ringkas_churn
from util import butuh

WARNA = {"Bertahan": "#25836B", "Churn": "#D65B57"}
DIMENSI = {
    "Negara": "country", "Usia": "Kelompok Usia", "Jenis kelamin": "gender",
    "Skor kredit": "Kelompok Skor", "Lama menjadi nasabah": "tenure",
    "Saldo": "Kelompok Saldo", "Jumlah produk": "products_number",
    "Kartu kredit": "Kartu Kredit", "Keanggotaan aktif": "Keanggotaan Aktif",
    "Estimasi gaji": "Kelompok Gaji",
}
NAMA_KOLOM = {
    "customer_id": "ID Nasabah", "country": "Negara", "gender": "Jenis Kelamin",
    "age": "Usia", "credit_score": "Skor Kredit", "tenure": "Lama Nasabah (tahun)",
    "balance": "Saldo", "products_number": "Jumlah Produk", "credit_card": "Kartu Kredit",
    "active_member": "Nasabah Aktif", "estimated_salary": "Estimasi Gaji",
    "churn": "Status Aktual", "peluang": "Peluang Churn", "prediksi": "Prediksi Model",
}


def angka(x):
    return f"{x:,}".replace(",", ".")


def ringkasan_nasabah(data):
    if data.empty:
        st.info("Dataset belum tersedia. Hubungi Admin untuk memuat data.")
        return
    jumlah, churn = len(data), int(data.churn.sum())
    kpi = [
        ("Total Nasabah", angka(jumlah)), ("Nasabah Churn", angka(churn)),
        ("Nasabah Bertahan", angka(jumlah - churn)), ("Tingkat Churn", f"{churn / jumlah:.1%}"),
        ("Tingkat Retensi", f"{1 - churn / jumlah:.1%}"),
        ("Nasabah Aktif", f"{data.active_member.mean():.1%}"),
    ]
    st.subheader("Ringkasan Nasabah")
    for kolom, (judul, nilai) in zip(st.columns(6), kpi):
        kolom.metric(judul, nilai)


def analisis_dimensi(data):
    if data.empty:
        st.info("Dataset belum tersedia.")
        return
    judul, pilihan = st.columns([2, 1])
    judul.subheader("Eksplorasi Data dan Visualisasi Churn")
    dimensi = pilihan.selectbox("Pilih dimensi", list(DIMENSI))
    kolom = DIMENSI[dimensi]
    ringkas = ringkas_churn(buat_fitur(data), kolom)
    ringkas[kolom] = ringkas[kolom].astype(str)
    lebar = ringkas.melt(id_vars=[kolom], value_vars=["Bertahan", "Churn"],
                         var_name="Status", value_name="Jumlah Nasabah")
    kiri, kanan = st.columns(2)
    jumlah = px.bar(lebar, x=kolom, y="Jumlah Nasabah", color="Status", barmode="group",
                    color_discrete_map=WARNA, title=f"Jumlah nasabah menurut {dimensi}")
    jumlah.update_layout(xaxis_title=dimensi, legend_title_text="", margin=dict(t=55, b=35))
    kiri.plotly_chart(jumlah, use_container_width=True)
    tingkat = px.bar(ringkas, x=kolom, y="Tingkat Churn (%)", text="Tingkat Churn (%)",
                     color_discrete_sequence=["#3978A8"], title=f"Tingkat churn menurut {dimensi}")
    tingkat.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    tingkat.add_hline(y=data.churn.mean() * 100, line_dash="dash", line_color=WARNA["Churn"],
                      annotation_text="Rata-rata keseluruhan")
    tingkat.update_layout(xaxis_title=dimensi, yaxis_title="Tingkat Churn (%)",
                          margin=dict(t=55, b=35))
    kanan.plotly_chart(tingkat, use_container_width=True)
    with st.expander("Lihat tabel ringkasan"):
        st.dataframe(ringkas.rename(columns={kolom: dimensi, "Jumlah": "Jumlah Nasabah",
                                            "Churn": "Jumlah Churn", "Bertahan": "Jumlah Bertahan"}),
                     use_container_width=True, hide_index=True)


def pilihan_model():
    metrik = db.query("SELECT * FROM evaluasi_model ORDER BY f1 DESC, sensitivitas DESC")
    if metrik.empty:
        st.info("Model belum tersedia. Admin dapat menjalankan pelatihan model.")
        return None, metrik
    return st.selectbox("Algoritma klasifikasi", metrik.model.tolist()), metrik


def evaluasi_model():
    kiri, kanan = st.columns([1.25, 1])
    kiri.subheader("Pemodelan dan Klasifikasi")
    kiri.caption("Evaluasi pada 25% data uji, dengan churn sebagai kelas positif.")
    metrik = db.query("SELECT * FROM evaluasi_model ORDER BY f1 DESC, sensitivitas DESC")
    if metrik.empty:
        kiri.info("Belum ada hasil evaluasi.")
        return None
    kiri.dataframe(metrik.rename(columns={"model": "Algoritma", "akurasi": "Akurasi",
                                         "presisi": "Presisi", "sensitivitas": "Sensitivitas",
                                         "f1": "Skor F1"}).style.format(
                                             {c: "{:.3f}" for c in ["Akurasi", "Presisi", "Sensitivitas", "Skor F1"]}),
                  use_container_width=True, hide_index=True)
    model = kanan.selectbox("Algoritma klasifikasi", metrik.model.tolist())
    hasil = db.baca_hasil(model)
    if not hasil.empty:
        sebaran = hasil.prediksi.map({0: "Bertahan", 1: "Churn"}).value_counts().rename_axis("Status").reset_index(name="Jumlah")
        bagan = px.pie(sebaran, names="Status", values="Jumlah", hole=.58, color="Status",
                       color_discrete_map=WARNA, title="Distribusi hasil klasifikasi")
        bagan.update_traces(textinfo="percent+value")
        kanan.plotly_chart(bagan, use_container_width=True)
    return model


def tabel_hasil(hasil):
    tampil = hasil.copy()
    for kolom in ["credit_card", "active_member", "churn", "prediksi"]:
        if kolom in tampil:
            label = {"credit_card": {0: "Tidak punya", 1: "Punya"},
                     "active_member": {0: "Tidak aktif", 1: "Aktif"},
                     "churn": {0: "Bertahan", 1: "Churn"},
                     "prediksi": {0: "Bertahan", 1: "Churn"}}[kolom]
            tampil[kolom] = tampil[kolom].map(label)
    if "Status Aktual" not in tampil and {"churn", "prediksi"}.issubset(hasil.columns):
        tampil["Kecocokan"] = (hasil.churn == hasil.prediksi).map({True: "Benar", False: "Salah"})
    return tampil.rename(columns=NAMA_KOLOM)


def unduh_tabel(tampil, nama):
    st.download_button("Unduh hasil CSV", tampil.to_csv(index=False).encode("utf-8-sig"),
                       file_name=nama, mime="text/csv")


def klasifikasi(model):
    if not model:
        return
    hasil = db.baca_hasil(model)
    st.subheader("Klasifikasi Setiap Nasabah")
    if hasil.empty:
        st.info("Hasil klasifikasi belum tersedia.")
        return
    tampil = tabel_hasil(hasil)
    unduh_tabel(tampil, "hasil_klasifikasi.csv")
    st.dataframe(tampil, use_container_width=True, hide_index=True,
                 column_config={"Peluang Churn": st.column_config.ProgressColumn(
                     "Peluang Churn", min_value=0, max_value=1, format="%.2f")})
    st.caption("Peluang untuk seluruh dataset berasal dari model yang dilatih ulang pada seluruh data.")


def dashboard():
    butuh("pemilik")
    st.header("Dasbor Churn Nasabah Bank")
    data = db.baca_nasabah()
    st.caption(f"Dataset aktif | {angka(len(data))} nasabah")
    ringkasan_nasabah(data)
    analisis_dimensi(data)
    model = evaluasi_model()
    klasifikasi(model)


def analisis():
    butuh("pemilik")
    st.header("Analisis Nasabah")
    analisis_dimensi(db.baca_nasabah())


def prediksi():
    butuh("pemilik")
    st.header("Prediksi Churn")
    model = evaluasi_model()
    klasifikasi(model)


def laporan():
    butuh("pemilik")
    st.header("Laporan Churn")
    data = db.baca_nasabah()
    ringkasan_nasabah(data)
    model, _ = pilihan_model()
    if model:
        klasifikasi(model)
