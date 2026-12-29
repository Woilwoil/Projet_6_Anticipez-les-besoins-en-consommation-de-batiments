"""API de prédiction de la consommation énergétique."""
import bentoml
import numpy as np
import pandas as pd

from features import construire_features


@bentoml.service(name="energy_prediction", traffic={"timeout": 30})
class EnergyPrediction:
    bento_model = bentoml.models.BentoModel("seattle_energy_rf:latest")

    def __init__(self) -> None:
        self.model = bentoml.sklearn.load_model(self.bento_model)

    @bentoml.api
    def predict(
        self,
        PrimaryPropertyType: str,
        Neighborhood: str,
        YearBuilt: int,
        NumberofBuildings: int,
        NumberofFloors: int,
        PropertyGFATotal: float,
        PropertyGFAParking: float,
        LargestPropertyUseTypeGFA: float,
        Latitude: float,
        Longitude: float,
        SecondLargestPropertyUseTypeGFA: float = 0,
        ThirdLargestPropertyUseTypeGFA: float = 0,
    ) -> dict:
        brut = pd.DataFrame([{
            "PrimaryPropertyType": PrimaryPropertyType,
            "Neighborhood": Neighborhood,
            "YearBuilt": YearBuilt,
            "NumberofBuildings": NumberofBuildings,
            "NumberofFloors": NumberofFloors,
            "PropertyGFATotal": PropertyGFATotal,
            "PropertyGFAParking": PropertyGFAParking,
            "LargestPropertyUseTypeGFA": LargestPropertyUseTypeGFA,
            "Latitude": Latitude,
            "Longitude": Longitude,
            "SecondLargestPropertyUseTypeGFA": SecondLargestPropertyUseTypeGFA,
            "ThirdLargestPropertyUseTypeGFA": ThirdLargestPropertyUseTypeGFA,
        }])
        prediction_log = self.model.predict(construire_features(brut))[0]
        return {"SiteEnergyUseWN_kBtu": round(float(np.expm1(prediction_log)), 0)}