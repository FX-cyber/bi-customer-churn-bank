from contextlib import closing
from datetime import datetime
import joblib
import db
from config import MODEL, FITUR
from fitur import sidik_data


def refresh():
    data = db.baca_nasabah()
    if data.empty:
        raise ValueError("Dataset belum tersedia.")
    paket = joblib.load(MODEL)
    sidik = sidik_data(data)
    if paket["sidik"] != sidik:
        raise ValueError("Dataset berubah. Latih ulang model sebelum memperbarui klasifikasi.")
    hasil = []
    for nama, model in paket["model"].items():
        prediksi = model.predict(data[FITUR])
        peluang = model.predict_proba(data[FITUR])[:, 1]
        hasil.extend((int(i), nama, float(p), int(k))
                     for i, p, k in zip(data.customer_id, peluang, prediksi))
    metrik = paket["metrik"]
    with closing(db.koneksi()) as con, con:
        con.execute("DELETE FROM hasil_klasifikasi")
        con.execute("DELETE FROM evaluasi_model")
        con.execute("DELETE FROM log_refresh")
        con.executemany("INSERT INTO hasil_klasifikasi VALUES (?,?,?,?)", hasil)
        con.executemany("INSERT INTO evaluasi_model VALUES (?,?,?,?,?)",
                        metrik[["model", "akurasi", "presisi", "sensitivitas", "f1"]]
                        .itertuples(index=False, name=None))
        con.execute("INSERT INTO log_refresh VALUES (?,?,?)",
                    (datetime.now().isoformat(timespec="seconds"), sidik, len(data)))
    return len(hasil)


if __name__ == "__main__":
    print(f"Refresh selesai: {refresh():,} hasil klasifikasi.")
