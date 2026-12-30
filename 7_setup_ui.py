from contextlib import closing
import auth
import db


def siapkan_ui():
    db.buat_tabel()
    with closing(db.koneksi()) as con, con:
        con.executescript("""
            CREATE TABLE IF NOT EXISTS pengguna (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE, nama TEXT NOT NULL, sandi TEXT NOT NULL,
                peran TEXT NOT NULL CHECK (peran IN ('admin','pemilik','pelanggan')),
                aktif INTEGER NOT NULL DEFAULT 1);
        """)
    pengguna = db.query("SELECT username FROM pengguna")
    if not pengguna.empty:
        return False
    for username, nama, sandi, peran in [
        ("admin", "Admin BI", "admin123", "admin"),
        ("management", "Management Bank", "management123", "pemilik"),
        ("crmteam", "Tim CRM", "crm123", "pelanggan"),
    ]:
        auth.tambah_pengguna(username, nama, sandi, peran)
    return True


if __name__ == "__main__":
    baru = siapkan_ui()
    print("Akun demo dibuat." if baru else "Akun pengguna sudah tersedia.")
