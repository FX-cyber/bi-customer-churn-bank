import db
from fitur import sidik_data


def cek(nama, kondisi):
    print(f"[{'LULUS' if kondisi else 'GAGAL'}] {nama}")
    return bool(kondisi)


def uji_integrasi():
    data = db.baca_nasabah()
    hasil = db.query("SELECT * FROM hasil_klasifikasi")
    metrik = db.query("SELECT * FROM evaluasi_model")
    log = db.query("SELECT * FROM log_refresh")
    return [
        cek("Dataset tersedia", not data.empty),
        cek("ID unik", data.customer_id.is_unique),
        cek("Target valid", data.churn.isin([0, 1]).all()),
        cek("Tiga model dievaluasi", len(metrik) == 3),
        cek("Setiap model memiliki hasil lengkap",
            len(hasil) == len(data) * 3 and not hasil.empty),
        cek("Peluang valid", hasil.peluang.between(0, 1).all()),
        cek("Prediksi valid", hasil.prediksi.isin([0, 1]).all()),
        cek("Metrik valid", metrik[["akurasi", "presisi", "sensitivitas", "f1"]].ge(0).all().all()
            and metrik[["akurasi", "presisi", "sensitivitas", "f1"]].le(1).all().all()),
        cek("Hasil sesuai dataset", not log.empty and log.iloc[-1]["sidik_data"] == sidik_data(data)),
    ]


if __name__ == "__main__":
    hasil = uji_integrasi()
    print(f"{sum(hasil)}/{len(hasil)} uji lulus")
    raise SystemExit(0 if all(hasil) else 1)
