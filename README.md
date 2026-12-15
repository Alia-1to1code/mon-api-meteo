# API Relevés Météo

Cette API pédagogique créée avec FastAPI permet d'enregistrer et de consulter des relevés envoyés par des stations météo : ville, température, humidité, description et coordonnées.

## Fonctionnalités

| Méthode | Route | Description | Accès |
|---|---|---|---|
| GET | `/releves` | Lister les relevés, avec filtre par ville et limite de résultats | Public |
| GET | `/releves/{releve_id}` | Consulter un relevé par son identifiant | Public |
| POST | `/releves` | Ajouter un relevé | Clé API |
| PUT | `/releves/{releve_id}` | Modifier un relevé | Clé API |
| DELETE | `/releves/{releve_id}` | Supprimer un relevé | Clé API |

Les opérations d'ajout, de modification et de suppression nécessitent une clé API transmise dans l'en-tête `x-api-key`.

## Stockage

Les relevés sont stockés en mémoire : ils sont perdus lorsque l'application redémarre.

## Documentation

Après le déploiement sur Render, ajoutez `/docs` à l'adresse de l'API pour consulter sa documentation interactive.