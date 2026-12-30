import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
import db
from config import ACAK, PROPORSI_UJI, MODEL, FITUR, KATEGORI, ANGKA
from fitur import sidik_data


def buat_model():
    algoritma = {
        "Random Forest": RandomForestClassifier(n_estimators=200, class_weight="balanced",
                                                random_state=ACAK, n_jobs=1),
        "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced",
                                                  random_state=ACAK),
        "Naive Bayes": GaussianNB(),
    }
    model = {}
    for nama, metode in algoritma.items():
        prep = ColumnTransformer([
            ("kategori", OneHotEncoder(handle_unknown="ignore", sparse_output=False), KATEGORI),
            ("angka", StandardScaler(), ANGKA),
        ])
        model[nama] = Pipeline([("prep", prep), ("klasifikasi", metode)])
    return model


def latih_model(data=None):
    if data is None:
        data = db.baca_nasabah()
    if data.empty or data.churn.nunique() != 2 or data.churn.value_counts().min() < 2:
        raise ValueError("Pelatihan memerlukan dua kelas churn dengan cukup data.")
    x_latih, x_uji, y_latih, y_uji = train_test_split(
        data[FITUR], data.churn, test_size=PROPORSI_UJI, stratify=data.churn, random_state=ACAK)
    model = buat_model()
    metrik = []
    for nama, algoritma in model.items():
        algoritma.fit(x_latih, y_latih)
        hasil = algoritma.predict(x_uji)
        metrik.append({"model": nama, "akurasi": accuracy_score(y_uji, hasil),
                       "presisi": precision_score(y_uji, hasil, zero_division=0),
                       "sensitivitas": recall_score(y_uji, hasil, zero_division=0),
                       "f1": f1_score(y_uji, hasil, zero_division=0)})
    # Model untuk klasifikasi seluruh nasabah dilatih ulang setelah evaluasi data uji.
    for algoritma in model.values():
        algoritma.fit(data[FITUR], data.churn)
    paket = {"model": model, "metrik": pd.DataFrame(metrik), "sidik": sidik_data(data)}
    joblib.dump(paket, MODEL)
    return paket


if __name__ == "__main__":
    hasil = latih_model()
    print(hasil["metrik"].to_string(index=False))
    print("Model disimpan:", MODEL.name)
