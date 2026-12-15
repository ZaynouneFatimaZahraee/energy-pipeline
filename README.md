
# Energy Pipeline


![tests](https://github.com/ZaynouneFatimaZahraee/energy-pipeline/actions/workflows/tests.yml/badge.svg)


Ce projet consiste à nettoyer et à fusionner les données de consommation électrique de la région PACA avec les données météorologiques de Marseille.

## Sources des données

Les données sont disponibles dans le dossier `data/frozen/` :

- `consumption_paca.csv` : données électriques provenant d'ODRÉ (éCO2mix).
- `weather_marseille.csv` : données météorologiques provenant d'Open-Meteo.

## Installation

### Avec uv

```bash
uv sync
```

## Configuration

Le fichier `config.toml` contient les paramètres du projet : le chemin des données, le code de la région et les coordonnées de Marseille.

## Traitement des données

Le fichier `transform.py` contient trois fonctions :

- `clean_consumption()` : nettoyage des données électriques.
- `clean_weather()` : nettoyage des données météorologiques.
- `build_hourly_table()` : fusion des deux tableaux.

Pour exécuter le traitement depuis la racine du projet :

```bash
uv run python -c "
import pandas as pd
from energy_pipeline.config import load_config
from energy_pipeline.transform import clean_consumption, clean_weather, build_hourly_table

config = load_config()
raw = pd.read_csv(config.data_dir / 'frozen' / 'consumption_paca.csv', sep=';')
meteo = pd.read_csv(config.data_dir / 'frozen' / 'weather_marseille.csv')

hourly = build_hourly_table(clean_consumption(raw), clean_weather(meteo))

print(hourly.head())
print(hourly.shape)
"
```

Avec conda, retirer le préfixe `uv run`.

Le tableau initial obtenu avec les données frozen contient 18 190 lignes et 9 colonnes.

## Colonnes du tableau final

| Colonne | Description |
|---|---|
| timestamp | Date et heure en UTC |
| consumption_mw | Consommation électrique (MW) |
| solar_mw | Production solaire (MW) |
| wind_mw | Production éolienne (MW) |
| hydro_mw | Production hydraulique (MW) |
| thermal_mw | Production thermique (MW) |
| temperature_c | Température (°C) |
| wind_kmh | Vitesse du vent (km/h) |
| humidity_pct | Humidité relative (%) |

## Tests

Avec uv :

```bash
uv run pytest
```

Avec conda :

```bash
pytest
```

Les trois tests permettent de vérifier :
- Le calcul de la moyenne horaire.
- La priorité des données consolidées.
- La conversion du texte en nombres.

Résultat attendu : 3 passed.

## Qualité du code

```bash
uv run ruff check
uv run ruff format
```
## TP2 - Pipeline de données

### Architecture du pipeline

```text
Ingestion -> Validation -> Transformation -> Validation -> Sauvegarde
```

### Exécution du pipeline

Avec les données locales (sans connexion Internet) :

```bash
uv run python -m energy_pipeline.pipeline --source frozen
```

Avec les données récentes provenant des API :

```bash
uv run python -m energy_pipeline.pipeline --source api
```

### Idempotence

Le pipeline peut être exécuté plusieurs fois sans créer de doublons.
En cas de timestamps identiques, les nouvelles données remplacent
les anciennes.

### Tests

Pour exécuter les tests :

```bash
uv run pytest
```

Les 8 tests vérifient les transformations, le fonctionnement hors
ligne, l'idempotence, la gestion des chemins contenant des espaces
et des accents ainsi que la validation des données.

## TP3 - Automatisation avec GitHub Actions

### Tests automatiques

Le workflow `tests.yml` est exécuté à chaque push et à chaque
Pull Request.

Il effectue les vérifications suivantes :

- Installation des dépendances avec `uv sync --locked`.
- Vérification de la qualité du code avec Ruff.
- Vérification du formatage du code.
- Exécution des 9 tests avec Pytest.

### Actualisation quotidienne des données

Le workflow `refresh.yml` est exécuté chaque jour à 05h17 UTC.

Il récupère les données des 10 derniers jours depuis les API,
exécute le pipeline et actualise le fichier
`data/processed/energy_hourly.parquet`.

Un commit automatique est créé uniquement si les données
ont changé.

Le workflow peut également être déclenché manuellement.

### Consultation des résultats

Les résultats des workflows et leurs logs sont disponibles
dans l'onglet Actions du dépôt GitHub.

## TP4 

- Calcul des KPIs de consommation énergétique.
- Classification des journées de forte consommation avec 5 familles de modèles.
- Clustering des profils journaliers avec K-Means et Gaussian Mixture.
- Suivi des expériences et versionnement des modèles avec MLflow.
- Génération des matrices de confusion.
- 18 tests réussis et workflow GitHub Actions validé.

### Résultats

- Classification : Gradient Boosting (F1 = 0.871).
- Clustering : K-Means avec k=2 (Silhouette = 0.408).

Les réponses sont disponibles dans `TP4_reponses.txt`
et les captures MLflow dans `reports/`.

## TP5 - Application Streamlit

L'application permet de consulter les résultats du pipeline
à travers quatre onglets :

- Indicators : visualisation des cinq KPI énergétiques et des graphiques.
- High-demand day : prédiction individuelle et par lot CSV,
  avec un seuil de décision interactif.
- Types of day : visualisation des profils hivernal et estival.
- Monitoring : suivi de la fraîcheur et de la complétude des données.

### Lancement de l'application

```bash
uv sync --locked
uv run streamlit run app/streamlit_app.py
```

L'application est accessible sur http://localhost:8501.

### Export des modèles

```bash
uv run python -m energy_pipeline.export_models
```

Les modèles et leurs model cards sont disponibles dans le dossier
`models/`, respectivement aux formats `.joblib` et `.json`.

L'application fonctionne sans réentraînement et sans accès
à la base MLflow locale.

### Tests et reproductibilité

- Ajout d'un smoke test vérifiant le démarrage de l'application.
- 19 tests réussis avec Pytest.
- Aucune erreur avec Ruff.
- Lancement réussi depuis un nouveau clone du dépôt.
- Rafraîchissement des données vérifié : passage de 18 430
  à 18 454 lignes, sans heure manquante sur les 30 derniers jours.

Les réponses aux questions sont disponibles dans `TP5_reponses.txt`.

## TP6 Monitoring

Le module de monitoring permet de surveiller la qualité des données
et les performances des modèles.

### Surveillance des données

- **Fraîcheur :** la dernière observation ne doit pas dater de plus
  de 72 heures.
- **Complétude :** le taux d'heures manquantes sur les 30 derniers
  jours ne doit pas dépasser 2 %.
- **Dérive des données (Data Drift) :** comparaison des 30 derniers
  jours avec la même période de l'année précédente, en utilisant
  la distance de Wasserstein avec un seuil de 0,1.

### Surveillance des modèles

- **Classification :** calcul de la précision et du rappel sur les
  30 derniers jours et comparaison avec la Model Card.
- **Clustering :** comparaison des proportions de chaque cluster
  entre la période actuelle et la période de référence.

### Exécution locale

Pour lancer le monitoring :

```bash
uv run python -m energy_pipeline.monitoring
```

Deux rapports sont générés :

- `reports/monitoring.html` : rapport détaillé généré avec Evidently.
- `reports/monitoring.json` : résumé des résultats du monitoring,
  utilisé par l'application Streamlit.

### Automatisation avec GitHub Actions

Le monitoring est exécuté automatiquement lors de l'actualisation
quotidienne des données.

Un workflow rouge indique un échec, notamment lorsque les données
sont trop anciennes ou incomplètes.

La dérive des données est signalée, mais ne bloque pas le workflow.

Le rapport HTML est conservé pendant 14 jours dans les Artifacts
de GitHub Actions. Le rapport JSON est enregistré dans le dépôt,
même en cas d'échec du contrôle de monitoring.

