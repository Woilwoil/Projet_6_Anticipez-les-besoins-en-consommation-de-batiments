"""Schémas Pydantic : ce que l'API accepte en entrée et renvoie en sortie."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

TypeBatiment = Literal[
    "Small- and Mid-Sized Office", "Other", "Warehouse", "Large Office",
    "Mixed Use Property", "Retail Store", "Hotel", "Worship Facility",
    "Distribution Center", "Supermarket / Grocery Store", "K-12 School",
    "Medical Office", "Self-Storage Facility", "Residence Hall",
    "Senior Care Community", "University", "Refrigerated Warehouse",
    "Restaurant", "Hospital", "Laboratory",
]

Quartier = Literal[
    "BALLARD", "CENTRAL", "DELRIDGE", "DOWNTOWN", "EAST", "GREATER DUWAMISH",
    "LAKE UNION", "MAGNOLIA / QUEEN ANNE", "NORTH", "NORTHEAST", "NORTHWEST",
    "SOUTHEAST", "SOUTHWEST",
]


class Batiment(BaseModel):
    # extra="forbid" : un champ inconnu (ex. faute de frappe) est refusé
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    # Bornes proches des valeurs observées dans les données d'entraînement
    PrimaryPropertyType: TypeBatiment
    Neighborhood: Quartier
    YearBuilt: int = Field(ge=1900, le=2016)
    NumberofBuildings: int = Field(ge=1, le=10)
    NumberofFloors: int = Field(ge=1, le=42)
    PropertyGFATotal: float = Field(ge=16_000, le=1_210_000, description="pieds carrés")
    PropertyGFAParking: float = Field(ge=0, description="pieds carrés")
    LargestPropertyUseTypeGFA: float = Field(gt=0, description="pieds carrés")
    SecondLargestPropertyUseTypeGFA: float = Field(default=0, ge=0)
    ThirdLargestPropertyUseTypeGFA: float = Field(default=0, ge=0)
    Latitude: float = Field(ge=47.49, le=47.74)
    Longitude: float = Field(ge=-122.42, le=-122.25)

    @field_validator("Neighborhood", mode="before")
    @classmethod
    def quartier_en_majuscules(cls, valeur):
        return valeur.strip().upper() if isinstance(valeur, str) else valeur

    @model_validator(mode="after")
    def surfaces_coherentes(self):
        if self.PropertyGFAParking >= self.PropertyGFATotal:
            raise ValueError("Le parking doit être plus petit que la surface totale.")
        # Marge de 50 % : dans les données, l'usage principal dépasse souvent le total
        if self.LargestPropertyUseTypeGFA > 1.5 * self.PropertyGFATotal:
            raise ValueError("La surface de l'usage principal est trop grande.")
        if self.SecondLargestPropertyUseTypeGFA > self.LargestPropertyUseTypeGFA:
            raise ValueError("Le 2e usage ne peut pas dépasser l'usage principal.")
        if self.ThirdLargestPropertyUseTypeGFA > self.SecondLargestPropertyUseTypeGFA:
            raise ValueError("Le 3e usage ne peut pas dépasser le 2e usage.")
        return self


class Prediction(BaseModel):
    SiteEnergyUseWN_kBtu: float = Field(ge=0)