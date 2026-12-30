import json
from contextlib import closing
from config import BASE
import db


def buat_data_web():
    with closing(db.koneksi()) as con:
        metrik = [dict(r) for r in con.execute("SELECT * FROM evaluasi_model ORDER BY f1 DESC")]
        ringkasan = [dict(r) for r in con.execute(
            "SELECT model, prediksi, COUNT(*) AS jumlah FROM hasil_klasifikasi GROUP BY model, prediksi")]
    if not metrik or not ringkasan:
        raise ValueError("Jalankan pelatihan dan refresh sebelum membuat data web.")
    (BASE / "web_data.json").write_text(
        json.dumps({"metrics": metrik, "distribution": ringkasan}, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    buat_data_web()
    print("Data web berhasil dibuat.")
