"""Feature engineering partagé entre l'entraînement et l'API (repris du notebook)."""
import pandas as pd

FEATURES_NUM = [
    "PropertyGFATotal", "NumberofFloors", "GFAparEtage", "ParkingRatio",
    "AgeDuBatiment", "UtilisationSecondaire", "UtilisationTertiaire",
    "NumberofBuildings", "RatioPrincipale", "Latitude", "Longitude",
]
FEATURES_CAT = ["PrimaryPropertyType", "Neighborhood", "TrancheConstruction"]


def construire_features(df: pd.DataFrame) -> pd.DataFrame:
    """Transforme les colonnes brutes en colonnes attendues par le modèle."""
    df = df.copy()
    df["Neighborhood"] = df["Neighborhood"].str.upper()  # DELRIDGE = Delridge
    df["AgeDuBatiment"] = 2016 - df["YearBuilt"]
    df["ParkingRatio"] = df["PropertyGFAParking"] / df["PropertyGFATotal"]
    df["GFAparEtage"] = df["PropertyGFATotal"] / df["NumberofFloors"].replace(0, 1)
    df["RatioPrincipale"] = (
        df["LargestPropertyUseTypeGFA"] / df["PropertyGFATotal"]
    ).clip(upper=1)
    df["UtilisationSecondaire"] = (df["SecondLargestPropertyUseTypeGFA"] > 0).astype(int)
    df["UtilisationTertiaire"] = (df["ThirdLargestPropertyUseTypeGFA"] > 0).astype(int)
    df["TrancheConstruction"] = pd.cut(
        df["YearBuilt"],
        bins=[0, 1930, 1960, 1980, 2000, 2010, 2017],
        labels=["avant_1930", "1930-1960", "1960-1980", "1980-2000", "2000-2010", "apres_2010"],
        right=False,
    )
    return df[FEATURES_NUM + FEATURES_CAT]