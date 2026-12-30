"""API de prédiction de la consommation énergétique."""
import bentoml
import numpy as np
import pandas as pd

from features import construire_features
from validation import Batiment, Prediction


@bentoml.service(name="energy_prediction", traffic={"timeout": 30})
class EnergyPrediction:
    bento_model = bentoml.models.BentoModel("seattle_energy_rf:latest")

    def __init__(self) -> None:
        self.model = bentoml.sklearn.load_model(self.bento_model)

    @bentoml.api(input_spec=Batiment)
    def predict(self, **donnees) -> Prediction:
        brut = pd.DataFrame([donnees])
        prediction_log = self.model.predict(construire_features(brut))[0]
        return Prediction(SiteEnergyUseWN_kBtu=round(float(np.expm1(prediction_log)), 0))