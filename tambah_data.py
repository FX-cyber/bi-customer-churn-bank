import argparse
import pandas as pd
import db
from impor_csv import baca_csv, periksa_data


def tambah_data(sumber):
    lama = db.baca_nasabah()
    baru = baca_csv(sumber)
    data = periksa_data(pd.concat([lama, baru], ignore_index=True))
    db.simpan_nasabah(data)
    return len(baru)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Tambah nasabah dari CSV dengan ID baru")
    parser.add_argument("csv", help="Lokasi CSV nasabah baru")
    args = parser.parse_args()
    print(f"Ditambahkan {tambah_data(args.csv):,} nasabah. Latih ulang model untuk memperbarui hasil.")
