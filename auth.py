import hashlib
import hmac
import os
import sqlite3
import db

PERAN = ["admin", "pemilik", "pelanggan"]


def hash_sandi(sandi, garam=None):
    garam = garam or os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", sandi.encode(), garam, 200_000)
    return garam.hex() + "$" + h.hex()


def cek_sandi(sandi, tersimpan):
    garam, h = tersimpan.split("$")
    baru = hashlib.pbkdf2_hmac("sha256", sandi.encode(), bytes.fromhex(garam), 200_000)
    return hmac.compare_digest(baru.hex(), h)


def masuk(username, sandi):
    df = db.query("SELECT * FROM pengguna WHERE username=? AND aktif=1",
                  (username.strip().lower(),))
    if df.empty or not cek_sandi(sandi, df.iloc[0]["sandi"]):
        return None                      # pesan sama untuk username salah / sandi salah
    r = df.iloc[0]
    return {"id": int(r["id"]), "username": r["username"], "nama": r["nama"], "peran": r["peran"]}


def tambah_pengguna(username, nama, sandi, peran="pelanggan"):
    username = username.strip().lower()
    if peran not in PERAN:
        raise ValueError("Peran tidak valid")
    if len(username) < 4 or not username.isalnum():
        raise ValueError("Username minimal 4 karakter, hanya huruf dan angka")
    if not nama.strip():
        raise ValueError("Nama wajib diisi")
    if len(sandi) < 6:
        raise ValueError("Kata sandi minimal 6 karakter")
    try:
        db.jalankan("INSERT INTO pengguna(username,nama,sandi,peran) VALUES (?,?,?,?)",
                    (username, nama.strip(), hash_sandi(sandi), peran))
    except sqlite3.IntegrityError:
        raise ValueError("Username sudah dipakai")


def ganti_sandi(id_pengguna, sandi_baru):
    if len(sandi_baru) < 6:
        raise ValueError("Kata sandi minimal 6 karakter")
    db.jalankan("UPDATE pengguna SET sandi=? WHERE id=?", (hash_sandi(sandi_baru), id_pengguna))
