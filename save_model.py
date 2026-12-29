"""Entraîne le Random Forest du notebook et l'enregistre dans le Model Store BentoML."""
import sys

import bentoml
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from features import FEATURES_CAT, FEATURES_NUM, construire_features

chemin_csv = sys.argv[1] if len(sys.argv) > 1 else "2016_Building_Energy_Benchmarking.csv"
TARGET = "SiteEnergyUseWN(kBtu)"

# Mêmes filtres que le notebook
df = pd.read_csv(chemin_csv)
df = df[
    df["Outlier"].isna()
    & (df["BuildingType"] == "NonResidential")
    & (df["ComplianceStatus"] == "Compliant")
    & (df[TARGET] > 0)
]

X = construire_features(df)
y_log = np.log1p(df[TARGET])

# Trimming 5 % - 95 % sur la cible, puis split
masque = y_log.between(y_log.quantile(0.05), y_log.quantile(0.95))
X_train, X_test, y_train, y_test = train_test_split(
    X[masque], y_log[masque], test_size=0.2, random_state=42
)

preprocessor = ColumnTransformer([
    ("num", Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ]), FEATURES_NUM),
    ("cat", Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ]), FEATURES_CAT),
])

# Meilleurs hyperparamètres trouvés par la GridSearch
pipeline = Pipeline([
    ("preprocessor", preprocessor),
    ("model", RandomForestRegressor(
        n_estimators=400, max_depth=None, max_features=0.5,
        min_samples_leaf=1, random_state=42,
    )),
])
pipeline.fit(X_train, y_train)

r2 = r2_score(y_test, pipeline.predict(X_test))
print(f"R² test (log) : {r2:.4f}")

modele = bentoml.sklearn.save_model(
    "seattle_energy_rf",
    pipeline,  # prétraitement + modèle ensemble
    signatures={"predict": {"batchable": False}},
    metadata={"r2_test_log": float(r2), "cible": "log1p(SiteEnergyUseWN(kBtu))"},
)
print(f"Modèle enregistré : {modele.tag}")