import argparse
import importlib
import time
import db
from config import MODEL
from fitur import sidik_data

latih_model = importlib.import_module("2_latih_model").latih_model
refresh = importlib.import_module("3_refresh").refresh
INTERVAL = 60


def perbarui_jika_berubah():
    data = db.baca_nasabah()
    if data.empty:
        print("Dataset belum tersedia.")
        return
    sidik = sidik_data(data)
    log = db.query("SELECT sidik_data FROM log_refresh")
    if MODEL.exists() and not log.empty and log.iloc[-1]["sidik_data"] == sidik:
        print("Data belum berubah.")
        return
    latih_model(data)
    print(f"Refresh selesai: {refresh():,} hasil klasifikasi.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Jadwal pembaruan klasifikasi churn")
    parser.add_argument("--once", action="store_true", help="Jalankan sekali")
    args = parser.parse_args()
    while True:
        try:
            perbarui_jika_berubah()
        except Exception as e:
            print("Pembaruan gagal:", e)
            if args.once:
                raise
        if args.once:
            break
        time.sleep(INTERVAL)
