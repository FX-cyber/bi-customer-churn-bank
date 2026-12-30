import streamlit as st


def kilas(pesan):
    """Pesan sukses yang bertahan satu kali rerun."""
    st.session_state["_kilas"] = pesan


def tampil_kilas():
    if "_kilas" in st.session_state:
        st.success(st.session_state.pop("_kilas"))


def butuh(peran):
    """Penjaga akses: dipanggil di awal setiap halaman."""
    user = st.session_state.get("user")
    if not user or user["peran"] != peran:
        st.error("Anda tidak memiliki akses ke halaman ini.")
        st.stop()
    return user


