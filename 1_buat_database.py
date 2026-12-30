import db
from impor_csv import impor_csv


def siapkan_database():
    db.buat_tabel()
    if db.baca_nasabah().empty:
        return impor_csv()
    return len(db.baca_nasabah())


if __name__ == "__main__":
    print(f"Database siap: {siapkan_database():,} nasabah.")
