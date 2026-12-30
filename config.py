from pathlib import Path

BASE = Path(__file__).parent
DB = BASE / "bi_penjualan.db"
MODEL = BASE / "model_penjualan.joblib"
DATASET = BASE / "dataset_penjualan.csv"
ACAK = 42
PROPORSI_UJI = 0.25
KOLOM_DATA = ["customer_id", "credit_score", "country", "gender", "age", "tenure",
              "balance", "products_number", "credit_card", "active_member",
              "estimated_salary", "churn"]
FITUR = [kolom for kolom in KOLOM_DATA if kolom not in ("customer_id", "churn")]
KATEGORI = ["country", "gender"]
ANGKA = [kolom for kolom in FITUR if kolom not in KATEGORI]
NAMA_PERAN = {"admin": "Admin", "pemilik": "Management", "pelanggan": "CRM"}
