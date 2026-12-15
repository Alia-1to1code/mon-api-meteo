# API météo

Cette API créée avec FastAPI permet de consulter et d'ajouter des relevés météo. L'ajout d'un relevé est protégé par une clé API.

## Lancer le projet

Installez les dépendances :

```bash
python -m pip install -r requirements.txt
```

Créez un fichier `.env` contenant votre clé dans la variable `WEATHER_API_KEY`, puis lancez l'API :

```bash
uvicorn main:app --reload
```

La documentation de l'API est disponible sur http://127.0.0.1:8000/docs.