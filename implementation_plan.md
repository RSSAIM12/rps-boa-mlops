# Pipeline MLOps Complet — BOA RPS (Bank of Africa)
## Système de Prédiction des Risques Psychosociaux (RPS)

Documentation technique détaillée reflétant **exactement** l'implémentation finale du projet, telle que codée et déployée. Ce projet est une plateforme MLOps de bout en bout destinée à la prédiction, l'analyse et la prévention des risques psychosociaux chez les employés de Bank of Africa.

---

## 1. Architecture Globale (Docker Compose)

L'application est entièrement conteneurisée via Docker Compose et se compose des services suivants :

```mermaid
graph TD
    A[Streamlit Dashboard :8501] -->|SQL Reads| B[(PostgreSQL :5432)]
    C[Airflow Webserver :8080] -->|Orchestration| D[Airflow Scheduler]
    D -->|Writes Predictions| B
    D -->|Trains Models| E[MLflow Tracking :5000]
    E -->|Metadata| B
    E -->|Artifacts| F[(MinIO S3 :9000)]
```

### Services Docker (`docker-compose.yml`)
- **`postgres`** : Base de données PostgreSQL 15 contenant la base métier `rps_db` (table `employes`, `predictions`, `pipeline_runs`) et la base interne d'Airflow `airflow_db`.
- **`minio` & `minio-init`** : Serveur de stockage objet compatible S3 utilisé par MLflow pour stocker les artefacts de modèles ML (fichiers `.pkl`, graphiques ROC).
- **`mlflow`** : Serveur de tracking MLflow pour le suivi des expérimentations, des hyperparamètres, et la gestion du "Model Registry" (promotion des modèles).
- **`airflow-webserver` & `airflow-scheduler`** : Orchestrateur Airflow configuré avec `LocalExecutor` pour exécuter les tâches périodiques.
- **`dashboard`** : Application web interactive Streamlit développée sur mesure.

---

## 2. Pipeline de Machine Learning (Airflow DAG)

Le pipeline principal est défini dans `dags/rps_monthly_pipeline.py`. Il s'exécute mensuellement (`@monthly`) et orchestre tout le processus MLOps.

### Étapes du Pipeline (`rps_boa_monthly_pipeline`)
1. **`check_db_ready`** : Vérifie la connexion à PostgreSQL.
2. **`generate_monthly_data`** : Génération ou extraction des données RH mensuelles.
3. **`preprocess_data`** : Transformation des données brutes en un dataset d'entraînement comportant **88 features** (variables catégorielles encodées, imputation des valeurs manquantes, calcul des soldes de congés, historiques, etc.).
4. **`retrain_model`** :
   - Pipeline de machine learning complet avec **SMOTE** pour traiter le déséquilibre des classes (très peu de risques critiques par rapport aux risques normaux).
   - Validation croisée (Cross-Validation).
   - Anti-overfitting.
   - Enregistrement des métriques (AUC-ROC, F1-Score, Recall) et des modèles dans **MLflow**.
5. **`evaluate_and_promote`** : Compare le modèle nouvellement entraîné avec le "Champion" actuel en production. Si les métriques sont meilleures, le nouveau modèle devient le "Champion".
6. **`predict_current`** : 
   - Exécute le modèle Champion sur l'effectif actuel.
   - Génère les scores de risque, les probabilités, et identifie les causes (Top Features expliquant la prédiction).
   - Insère les résultats dans la table `predictions` de PostgreSQL.
7. **`send_alerts`** : 
   - Envoi de notifications par email (via SMTP simulé/capturé) aux managers RH pour les employés classés à risque "Élevé" ou "Critique".

---

## 3. L'Interface Utilisateur (Dashboard Streamlit)

Le dashboard est accessible sur le port **8501**. Il est conçu avec un thème "Bank of Africa" (fond clair dégradé, textes bleus/dorés) et est entièrement sécurisé par une page de login (`admin` / `admin123`).

### Pages et Fonctionnalités
- **📊 Tableau de Bord (Overview)** :
  - **4 KPI Cards** dynamiques : Effectif total, Employés à risque, État Normal, Vigilance Modérée.
  - **Donut Chart** : Répartition procentuelle des niveaux de risque.
  - **Bar Chart (Siège vs Réseau)** : Comparaison des risques selon le lieu d'affectation.
  - **Line Chart (Évolution)** : Tendance mensuelle du score PSY.
  - **Horizontal Bar** : Top des causes/facteurs déclenchant les risques.
  
- **👥 Employés à Risque** :
  - Outil complet de gestion des employés.
  - **4 Filtres croisés** : Recherche par ID (Matricule), Recherche par Nom, Sélecteur Siège/Réseau, Sélecteur de niveau de risque.
  - **Tableau de résultats interactif** avec barres de score colorées.
  - **Panneau Profil Détaillé (Bouton 👁️ Profil)** : Affiche la jauge de risque, les informations RH complètes, et la liste textuelle des facteurs/causes ayant influencé la prédiction de l'IA. *(Gère intelligemment le dédoublonnage des historiques)*.

- **🚨 Alertes** : Interface listant l'historique des alertes déclenchées.
- **🧠 Performance des Modèles** : Tracking et historique des performances (AUC, F1) des différents runs MLflow, visibles directement dans Streamlit.
- **🔄 Suivi Pipeline** : Permet aux admins de voir l'état des exécutions Airflow et des enregistrements en base de données.
- **⚙️ Configuration Admin** : Panneau de réglage des seuils et paramètres globaux.

---

## 4. Technologies et Outils Utilisés

| Composant | Technologie |
|-----------|-------------|
| **Langage** | Python 3.11 |
| **Orchestration ML** | Apache Airflow 2.8+ |
| **Tracking Modèles** | MLflow |
| **Stockage Artefacts** | MinIO (S3 Compatible) |
| **Base de Données** | PostgreSQL 15 |
| **Data Processing** | Pandas, Scikit-Learn, Imbalanced-learn (SMOTE) |
| **Visualisation** | Streamlit, Plotly, CSS personnalisé |
| **Infrastructure** | Docker, Docker Compose |

---

## 5. Spécificités Techniques & Corrections Apportées

Durant le développement, plusieurs défis techniques ont été relevés et intégrés au code final :
1. **Dédoublonnage des prédictions Dashboard** : La requête/logique sur la page "Employés à Risque" garde systématiquement la dernière prédiction (le run le plus récent) pour éviter le bug `DuplicateWidgetID` causé par des matricules présents sur plusieurs mois.
2. **Dimensionnalité du Modèle** : Correction d'une incompatibilité de matrices (1D vs 2D) lors du `predict_proba` dans la tâche Airflow, assurant que le système extrait correctement les probabilités positives.
3. **Robustesse SMTP** : Le module `email_utils.py` capture toutes les exceptions réseaux (ex: `socket.gaierror`) lors de la notification pour éviter de faire échouer le pipeline complet si le serveur SMTP n'est pas joignable.
4. **Schéma DB et Jointures** : Les vues du Dashboard utilisent des jointures SQL complexes (via `db_connector.py`) entre la table `predictions` et la table mère `employes` pour pouvoir agréger les risques hiérarchiquement (ex: Lieu, Pôle, Département).
5. **Ergonomie UI** : Suppression d'éléments de navigation superflus (Sélecteur de langue, Vue "Analyse Hiérarchique") pour concentrer le workflow RH sur l'essentiel. Application de styles CSS injectés de façon globale avec des couleurs de marque (BOA Blue & Gold).

---

## 6. Structure et Schéma des Fichiers du Projet

Voici l'arborescence complète et exacte du projet MLOps déployé :

```text
Projet_RPS_BOA/
├── docker-compose.yml                # Définition de l'infrastructure Docker (Postgres, MLflow, Airflow, Dashboard, MinIO)
├── .env                              # Variables d'environnement secrètes (non versionnées)
├── requirements.txt                  # Dépendances Python globales
├── implementation_plan.md            # Ce fichier de documentation
├── fix_project.py                    # Script utilitaire d'initialisation
│
├── airflow/                          # Configuration image Airflow personnalisée
│   ├── Dockerfile                    # Dockerfile basé sur apache/airflow:2.8.1-python3.11
│   └── requirements.txt              # Dépendances spécifiques pour l'orchestrateur (imbalanced-learn, mlflow, etc.)
│
├── dags/                             # Dossier monté dans Airflow pour les DAGs
│   ├── rps_monthly_pipeline.py       # Le DAG principal (extraction, preprocessing, SMOTE, ML, évaluation, predictions)
│   └── utils/
│       ├── __init__.py
│       └── email_utils.py            # Logique d'envoi d'emails SMTP (capture des erreurs DNS)
│
├── dashboard/                        # Application Streamlit
│   ├── Dockerfile                    # Dockerfile pour construire l'image UI
│   ├── app.py                        # Point d'entrée principal Streamlit (Routing & Sidebar)
│   ├── db_connector.py               # Requêtes SQL avancées (jointures employés ↔ prédictions)
│   ├── i18n.py                       # Gestion des traductions (bien que l'UI soit désormais en FR)
│   ├── assets/
│   │   └── style.css                 # Thème personnalisé Bank of Africa (couleurs, mesh gradients, classes CSS)
│   └── _views/                       # Pages de l'application
│       ├── overview.py               # Tableau de bord global (KPIs, graphiques Donut/Bar/Line/Causes)
│       ├── employees.py              # Liste des employés avec filtres et Profil individuel (Jauge, Infos, Causes)
│       ├── alerts.py                 # Interface des alertes générées
│       ├── model_tracking.py         # Visualisation des performances MLflow
│       ├── pipeline_status.py        # État des exécutions du DAG Airflow
│       └── admin_config.py           # Panneau d'administration
│
├── init_scripts/                     # Scripts de démarrage Docker
│   └── init_db.sql                   # Création du schéma de base (table `employes`, `predictions`, `pipeline_runs`)
│
├── mlflow/                           # Configuration image MLflow
│   └── Dockerfile                    # Dockerfile serveur MLflow tracking avec boto3 (S3) et psycopg2
│
└── src/                              # Code ML & Tests (monté dans Airflow)
    ├── pipeline.py                   # Fonctions métiers ML (génération de données synthétiques 88 variables)
    └── tests/                        # Tests unitaires
        ├── test_pipeline.py
        └── test_model.py
```
