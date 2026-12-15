import os
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Importer `app` déclenche le load_dotenv() exécuté dans main.py :
# la clé attendue est donc déjà chargée en mémoire ici.
CLE_API = os.getenv("WEATHER_API_KEY")


def test_lister_releves_est_public():
    reponse = client.get("/releves")
    assert reponse.status_code == 200
    assert isinstance(reponse.json(), list)


def test_creer_releve_sans_cle_echoue():
    reponse = client.post(
        "/releves",
        json={"ville": "Paris", "temperature": 12.0, "humidite": 80},
    )
    assert reponse.status_code == 422  # en-tête x-api-key manquant


def test_creer_releve_avec_mauvaise_cle_echoue():
    reponse = client.post(
        "/releves",
        json={"ville": "Paris", "temperature": 12.0, "humidite": 80},
        headers={"x-api-key": "mauvaise-cle"},
    )
    assert reponse.status_code == 401


def test_creer_releve_avec_bonne_cle_reussit():
    reponse = client.post(
        "/releves",
        json={"ville": "Nice", "temperature": 21.0, "humidite": 55},
        headers={"x-api-key": CLE_API},
    )
    assert reponse.status_code == 200
    assert reponse.json()["ville"] == "Nice"


def test_lire_releve_introuvable():
    reponse = client.get("/releves/999999")
    assert reponse.status_code == 404


def test_creer_releve_temperature_invalide():
    reponse = client.post(
        "/releves",
        json={"ville": "Lyon", "temperature": 999, "humidite": 80},
        headers={"x-api-key": CLE_API},
    )
    assert reponse.status_code == 422