import importlib
import streamlit as st
import auth
import db
import halaman_admin as adm
import halaman_pelanggan as crm
import halaman_pemilik as man
from config import NAMA_PERAN

MENU = {
    "pemilik": [("Dashboard Churn", man.dashboard, "dashboard"),
                ("Analisis Nasabah", man.analisis, "analisis"),
                ("Prediksi Churn", man.prediksi, "prediksi"),
                ("Laporan", man.laporan, "laporan")],
    "pelanggan": [("Dashboard CRM", crm.dashboard, "dashboard-crm"),
                  ("Daftar Nasabah", crm.daftar, "daftar-nasabah"),
                  ("Risiko Churn", crm.risiko, "risiko"),
                  ("Analisis Segmen", crm.segmen, "segmen"),
                  ("Ekspor Data", crm.ekspor, "ekspor")],
    "admin": [("Dashboard Admin", adm.dashboard, "dashboard-admin"),
              ("Kelola Dataset", adm.dataset, "dataset"),
              ("Kelola Model", adm.model, "model"),
              ("Kelola Pengguna", adm.pengguna, "pengguna")],
}


@st.cache_resource(show_spinner="Menyiapkan dataset dan model untuk pertama kali...")
def siapkan_aplikasi():
    importlib.import_module("1_buat_database").siapkan_database()
    importlib.import_module("7_setup_ui").siapkan_ui()
    metrik = db.query("SELECT COUNT(*) AS n FROM evaluasi_model")
    if metrik.iloc[0]["n"] == 0:
        importlib.import_module("2_latih_model").latih_model()
        importlib.import_module("3_refresh").refresh()
    return True


def halaman_masuk():
    kiri, tengah, kanan = st.columns([1, 1.4, 1])
    with tengah:
        st.title("BI Customer Churn")
        st.caption("Sistem analisis nasabah bank")
        with st.form("form_masuk"):
            st.subheader("Masuk")
            username = st.text_input("Username")
            sandi = st.text_input("Kata sandi", type="password")
            if st.form_submit_button("Masuk", use_container_width=True):
                user = auth.masuk(username, sandi)
                if user:
                    st.session_state["user"] = user
                    st.rerun()
                st.error("Username atau kata sandi salah.")
        with st.expander("Akun demo"):
            st.write("Management: `management` / `management123`")
            st.write("CRM: `crmteam` / `crm123`")
            st.write("Admin: `admin` / `admin123`")


def main():
    st.set_page_config(page_title="BI Customer Churn Bank", layout="wide")
    siapkan_aplikasi()
    st.markdown("""<style>
        .block-container {padding-top: 2rem; padding-bottom: 2rem}
        [data-testid="stMetric"] {background: #f6f8fa; border: 1px solid #e7ebef;
            padding: .7rem; border-radius: .55rem}
        [data-testid="stMetricLabel"] {color: #52606d}
    </style>""", unsafe_allow_html=True)
    user = st.session_state.get("user")
    if not user:
        halaman_masuk()
        return
    halaman = [st.Page(f, title=t, url_path=p) for t, f, p in MENU[user["peran"]]]
    nav = st.navigation(halaman)
    with st.sidebar:
        st.markdown(f"**{user['nama']}**")
        st.caption(f"Peran: {NAMA_PERAN[user['peran']]}")
        if st.button("Keluar"):
            st.session_state.clear()
            st.rerun()
    nav.run()


if __name__ == "__main__":
    main()
