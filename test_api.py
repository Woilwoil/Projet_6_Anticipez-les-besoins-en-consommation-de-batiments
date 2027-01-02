"""Interroge l'API : python test_api.py [URL]"""
import json
import sys
import urllib.error
import urllib.request

url = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000").rstrip("/")

batiment = {
    "PrimaryPropertyType": "Hotel", "Neighborhood": "DOWNTOWN", "YearBuilt": 1996,
    "NumberofBuildings": 1, "NumberofFloors": 11, "PropertyGFATotal": 103566,
    "PropertyGFAParking": 15064, "LargestPropertyUseTypeGFA": 83880,
    "SecondLargestPropertyUseTypeGFA": 15064, "ThirdLargestPropertyUseTypeGFA": 4622,
    "Latitude": 47.61317, "Longitude": -122.33393,
}


def interroger(nom, donnees):
    requete = urllib.request.Request(
        f"{url}/predict",
        data=json.dumps(donnees).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(requete, timeout=60) as reponse:
            print(nom, reponse.status, reponse.read().decode())
    except urllib.error.HTTPError as erreur:
        print(nom, erreur.code, erreur.read().decode())


interroger("Requête valide :", batiment)
interroger("Requête invalide :", {**batiment, "NumberofFloors": -5})