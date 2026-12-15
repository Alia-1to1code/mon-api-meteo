
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field, ConfigDict
import os
from dotenv import load_dotenv


tags_metadata = [
    {
        "name": "Relevés",
        "description": "Créer, consulter, modifier et supprimer des relevés météo.",
    },
]

app = FastAPI(
    title="API Relevés Météo",
    description=(
        "Une API pédagogique permettant d'enregistrer et de consulter des relevés météo envoyés par des stations."
    ),
    version="1.0.0",
    openapi_tags=tags_metadata,
)


# ── Clé API ──────────────────────────────────────────────────────
load_dotenv()

CLE_API_ATTENDUE = os.getenv("WEATHER_API_KEY")

if not CLE_API_ATTENDUE:
    raise RuntimeError("La variable WEATHER_API_KEY est absente du fichier .env.")


def verifier_cle_api(x_api_key: str = Header()):
    if x_api_key != CLE_API_ATTENDUE:
        raise HTTPException(status_code=401, detail="Clé API invalide ou manquante")
    return x_api_key


# ── Modèles ──────────────────────────────────────────────────────
class Coordonnees(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)


class Releve(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "ville": "Paris",
                "temperature": 12.5,
                "humidite": 78,
                "description": "ciel nuageux",
                "coordonnees": {
                    "lat": 48.8566,
                    "lon": 2.3522
                },
                "capteur_id": "STATION-001"
            }
        }
    )

    ville: str = Field(min_length=2, max_length=50)
    temperature: float = Field(ge=-90, le=60)
    humidite: int = Field(ge=0, le=100)
    description: str = ""
    coordonnees: Coordonnees | None = None
    capteur_id: str = "inconnu"



class ReleveOut(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": 1,
                "ville": "Paris",
                "temperature": 12.5,
                "humidite": 78,
                "description": "ciel nuageux",
                "coordonnees": {
                    "lat": 48.8566,
                    "lon": 2.3522
                }
            }
        }
    )

    id: int
    ville: str
    temperature: float
    humidite: int
    description: str
    coordonnees: Coordonnees | None = None



# ── Stockage en mémoire ──────────────────────────────────────────
releves: list[dict] = []
prochain_id = 1


# ── CREATE ────────────────────────────────────────────────────────
# Écriture : protégée par la dépendance
@app.post(
    "/releves",
    status_code=201,
    response_model=ReleveOut,
    summary="Créer un relevé météo",
    description="Enregistre un nouveau relevé envoyé par une station météo autorisée.",
    response_description="Le relevé créé, avec son identifiant généré par le serveur.",
    tags=["Relevés"],
)
def creer_releve(releve: Releve, cle: str = Depends(verifier_cle_api)):
    global prochain_id
    nouveau_releve = releve.model_dump()
    nouveau_releve["id"] = prochain_id
    releves.append(nouveau_releve)
    prochain_id += 1
    return nouveau_releve


# ── READ : lister ─────────────────────────────────────────────────
# Lecture : toujours publique, pas de Depends
@app.get(
    "/releves",
    response_model=list[ReleveOut],
    summary="Lister les relevés météo",
    description="Retourne la liste des relevés météo enregistrés. Il est possible de filtrer les résultats par ville et de limiter le nombre de relevés retournés.",
    response_description="La liste des relevés météo correspondant aux critères de recherche.",
    tags=["Relevés"],
)
def lister_releves(ville: str | None = None, limite: int = 10):
    resultats = releves
    if ville is not None:
        resultats = [r for r in resultats if r["ville"].lower() == ville.lower()]
    return resultats[:limite]


# ── READ : lire un relevé précis ──────────────────────────────────
# Lecture : toujours publique, pas de Depends
@app.get(
    "/releves/{releve_id}",
    response_model=ReleveOut,
    summary="Consulter un relevé météo",
    description="Retourne les informations d'un relevé météo à partir de son identifiant.",
    response_description="Le relevé météo correspondant à l'identifiant demandé.",
    tags=["Relevés"],
    responses={
        404: {"description": "Relevé introuvable."}
    },
)
def lire_releve(releve_id: int):
    for releve in releves:
        if releve["id"] == releve_id:
            return releve
    raise HTTPException(status_code=404, detail="Relevé introuvable")


# ── UPDATE ────────────────────────────────────────────────────────
# Écriture : protégée par la dépendance
@app.put(
    "/releves/{releve_id}",
    response_model=ReleveOut,
    summary="Modifier un relevé météo",
    description="Remplace les informations d'un relevé météo existant. Cette opération nécessite une clé API valide.",
    response_description="Le relevé météo mis à jour.",
    tags=["Relevés"],
    responses={
        401: {"description": "Clé API invalide ou manquante."},
        404: {"description": "Relevé introuvable."}
    },
)
def modifier_releve(releve_id: int, releve: Releve, cle: str = Depends(verifier_cle_api)):
    for i, existant in enumerate(releves):
        if existant["id"] == releve_id:
            releve_modifie = releve.model_dump()
            releve_modifie["id"] = releve_id
            releves[i] = releve_modifie
            return releve_modifie
    raise HTTPException(status_code=404, detail="Relevé introuvable")


# ── DELETE ────────────────────────────────────────────────────────
# Écriture : protégée par la dépendance
@app.delete(
    "/releves/{releve_id}",
    status_code=204,
    summary="Supprimer un relevé météo",
    description="Supprime définitivement un relevé météo à partir de son identifiant. Cette opération nécessite une clé API valide.",
    response_description="Aucun contenu n'est retourné lorsque la suppression est effectuée.",
    tags=["Relevés"],
    responses={
        401: {"description": "Clé API invalide ou manquante."},
        404: {"description": "Relevé introuvable."}
    },
)
def supprimer_releve(releve_id: int, cle: str = Depends(verifier_cle_api)):
    for i, existant in enumerate(releves):
        if existant["id"] == releve_id:
            releves.pop(i)
            return
    raise HTTPException(status_code=404, detail="Relevé introuvable")
