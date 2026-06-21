# 📘 Documentation Complète — Plateforme RPS Bank of Africa

> **Projet de Fin d'Études (PFE)** — Système MLOps de détection des Risques Psychosociaux (RPS)
> Plateforme de détection précoce des collaborateurs en souffrance, avec pipeline d'entraînement
> automatisé mensuel, dashboard décisionnel RH et assistant IA conversationnel.

Ce document explique **toute** l'architecture du système, le **schéma de la base de données**,
et le **rôle de chaque fichier** du code. Il sert de support pour la soutenance.

---

## 1. Vue d'ensemble — À quoi sert le système ?

L'objectif métier est de **détecter en amont** les employés de Bank of Africa exposés à un
**risque psychosocial** (stress chronique, burnout, désengagement, souffrance au travail) afin de
permettre une **intervention RH proactive** *avant* que la situation ne se dégrade (arrêt maladie,
départ, conflit).

Le système répond à deux questions par employé, chaque mois :
- **Attrition** : l'employé risque-t-il de partir ?
- **Attrition PSY (RPS)** : l'employé présente-t-il des signaux de souffrance psychosociale ?

Le tout est industrialisé en **MLOps niveau 2** : pipeline automatisé, ré-entraînement mensuel,
suivi des versions de modèles, comparaison automatique champion/challenger, alertes email, et
dashboard décisionnel.

### Chaîne de valeur (du brut à la décision)

```
Données RH (Excel / PostgreSQL)
        │
        ▼
  [ Preprocessing + Feature Engineering ]   ← src/preprocessing/pipeline.py
        │
        ▼
  [ Entraînement de 10 modèles ML ]         ← src/models/train.py
        │  (meilleur = "Champion", suivi MLflow)
        ▼
  [ Prédiction mensuelle par employé ]      ← src/models/predict.py
        │  score_psy + niveau_risque + causes RH
        ▼
  [ Base PostgreSQL : table predictions ]
        │
        ├──► Dashboard Streamlit (RH)        ← dashboard/
        ├──► Alertes Email (cas critiques)   ← src/alerts/ + dags/utils/email_utils.py
        └──► Assistant IA (Text-to-SQL)      ← dashboard/ai_assistant.py
```

---

## 2. Architecture technique (les services Docker)

Tout tourne dans **Docker Compose** ([docker-compose.yml](docker-compose.yml)). Chaque brique est un conteneur :

| Service | Image / Build | Port | Rôle |
|---|---|---|---|
| **postgres** | `postgres:15` | 5432 | Base de données centrale (3 bases : `rps_db`, `airflow_db`, `mlflow_db`) |
| **minio** | `minio/minio` | 9000 / 9001 | Stockage objet S3 — artefacts des modèles MLflow |
| **minio-init** | `minio/mc` | — | Crée le bucket `mlflow-artifacts` au démarrage |
| **mlflow** | build `mlflow/` | 5000 | Serveur de **suivi d'expériences** + registre de modèles |
| **airflow-init** | build `airflow/` | — | Initialise la BDD Airflow + crée l'admin |
| **airflow-webserver** | build `airflow/` | 8080 | Interface web d'orchestration des pipelines |
| **airflow-scheduler** | build `airflow/` | — | Exécute le DAG mensuel selon le cron |
| **dashboard** | build `dashboard/` | 8501 | Application **Streamlit** (interface RH) |
| **ngrok** | `ngrok/ngrok` | — | Tunnel HTTPS public (démo à distance) |
| **pgadmin** | `dpage/pgadmin4` | 5050 | Interface web d'administration PostgreSQL |

### Pourquoi 3 bases PostgreSQL ?
- `rps_db` → les **données métier** (employés, prédictions…). C'est LA base du projet.
- `airflow_db` → l'état interne d'Airflow (séparé pour éviter les conflits de migration).
- `mlflow_db` → les métadonnées des expériences MLflow.

---

## 3. Le schéma de la base de données (`rps_db`)

Défini dans [init_scripts/init_db.sql](init_scripts/init_db.sql). Toutes les tables se joignent à
`employes` via la clé **`matricule`**.

### 3.1 Tables de données RH (entrées du modèle)

| Table | Contenu | Colonnes clés |
|---|---|---|
| **employes** | Profil de chaque collaborateur (la table maître) | `matricule` (PK), `poste`, hiérarchie (`hier_pole`, `hier_departement`…), `salaire_brut_mad`, `anciennete_ans`, **`attrition`** (0/1), **`attrition_psy`** (0/1) |
| **absences** | Absences, retards, certificats psy | `nombre_jours`, `nb_retards_mois`, `cert_psy`, `motif_code` |
| **evaluations** | Évaluations annuelles | `note_n1`, `auto_evaluation`, `ecart_auto_n1`, `potentiel` |
| **conges** | Soldes de congés | `droits_restants_n`, `total_solde` |
| **formations** | Formations suivies | `titre`, `statut`, `date_debut` |
| **missions** | Missions | `nature_mission`, `montant_total` |
| **mobilites** | Mobilités internes | `poste_dest`, `unite_dest` |
| **diplomes** | Diplômes | `niveau`, `specialite` |
| **pointage** | Heures supplémentaires (surcharge — *Karasek*) | `nb_heures_sup` |
| **historique_responsable** | Changements de manager (instabilité — *Siegrist ERI*) | `responsable_matricule`, `date_debut` |
| **sanctions** | Sanctions disciplinaires (*INRS axe 4*) | `type_sanction`, `gravite` |

> 💡 **Ancrage scientifique** : les indicateurs s'appuient sur des modèles reconnus de RPS —
> **Karasek & Theorell** (demande/contrôle), **Siegrist ERI** (effort/récompense),
> **Maslach** (burnout), grille **INRS / HAS**. C'est un argument fort en soutenance.

### 3.2 Tables de résultats (sorties du système)

| Table | Contenu | Colonnes clés |
|---|---|---|
| **predictions** | Le résultat mensuel par employé | `mois_cycle`, `matricule`, **`score_psy`** (0..1), **`niveau_risque`** (Critique/Élevé/Modéré/Faible/Très Faible), **`cause_risque`** (JSON explicatif) |
| **model_champions** | Historique des modèles déployés | `model_name`, `auc_roc`, `f1_score`, `target`, `statut` (candidate/champion) |
| **alerts_log** | Journal des alertes email envoyées | `alert_type`, `niveau_risque`, `recipient` |
| **pipeline_runs** | Journal des exécutions du pipeline | `phase`, `status`, `n_employees`, `n_high_risk` |

### 3.3 Vues SQL
- `v_latest_predictions` — la dernière prédiction connue de chaque employé.
- `v_dept_risk_stats` — statistiques de risque agrégées par département.

### ⚠️ 3.4 Point crucial pour la soutenance : « combien d'employés ? »

Il y a **deux totaux** qu'il faut savoir distinguer :

| Chiffre | Signification | Requête |
|---|---|---|
| **≈ 11 072** | Toutes les lignes de `employes`, **y compris les employés partis** (`attrition = 1`) | `SELECT COUNT(*) FROM employes` |
| **≈ 4 711** | **Effectif réellement suivi** = employés **actifs** | `SELECT COUNT(*) FROM employes WHERE attrition = 0` |

👉 **Tout le dashboard** affiche le chiffre des **actifs (4 711)** : chaque requête de
[db_connector.py](dashboard/db_connector.py) filtre `WHERE e.attrition = 0`.
C'est le bon chiffre à présenter (« nous suivons ~4 711 collaborateurs actifs »).

Le 11 072 est juste la taille totale de la table historique. L'assistant IA a été corrigé
pour filtrer les actifs par défaut et rester cohérent avec le dashboard.

---

## 4. Le cœur ML — `src/`

### 4.1 `src/preprocessing/pipeline.py` — Préparation des données
La fonction **`preprocess(df, fit=...)`** transforme la table brute en matrice de features prête
pour le ML. Elle gère deux modes :
- `fit=True` (**entraînement**) : apprend les transformations (imputation, encodage, scaling) et
  les sauvegarde dans un dictionnaire `artifacts`.
- `fit=False` (**inférence**) : réapplique les transformations apprises pour prédire.

`build_features()` crée les **features composites RPS** métier :
- `feat_stress_score` — indice de stress (cert. psy, retards, écart d'évaluation…).
- `feat_desengagement` — formations, missions, solde de congés non pris.
- `feat_instabilite`, `feat_degradation`, `feat_flag_cert_psy`, etc.

Étapes : imputation (médiane / mode) → **LabelEncoding** (`LABEL_COLS`) → **OneHotEncoding**
(`OHE_COLS`) → **StandardScaler**. Les colonnes identifiantes/cibles sont retirées (`DROP_COLS`).

### 4.2 `src/models/train.py` — Entraînement multi-modèles
**`train_all_models(...)`** entraîne **~10 modèles** en compétition :
LogisticRegression, RidgeClassifier, DecisionTree, RandomForest, ExtraTrees, GradientBoosting,
HistGradientBoosting, AdaBoost, **XGBoost**, **LightGBM**.

Points techniques :
- **SMOTE** pour rééquilibrer les classes (le RPS est un événement rare).
- **RandomizedSearchCV** + validation croisée stratifiée (5 folds) pour l'optimisation des
  hyperparamètres.
- **Warm-start RAG** : on enrichit les grilles d'hyperparamètres avec les meilleurs paramètres
  des entraînements passés (récupérés via MLflow).
- Métriques : **AUC-ROC** (critère de sélection du champion), F1, précision, rappel, MCC, KS,
  Brier. Seuil optimal calculé par l'indice de **Youden**.

Le modèle avec le **meilleur AUC** devient le **Champion**.

### 4.3 `src/models/predict.py` — Inférence + explication RH
**`predict_employees(...)`** génère, pour chaque employé :
- `score_psy` (probabilité 0..1, **rescalée par bandes** pour rester lisible : Critique = 85–100,
  Élevé = 70–85, etc.),
- `niveau_risque` — avec un **fallback par percentile** (`assign_niveaux_percentile`) si les scores
  absolus sont tous bas (cas classique de classe rare),
- **`cause_risque`** — la fonction **`compute_causes_rh()`** traduit les valeurs brutes en
  **explications RH lisibles et priorisées** (« 2 certificats psychiatriques détectés »,
  « solde de congés critique »…). C'est l'**explicabilité (XAI)** du système, argument clé.

### 4.4 `src/data_generation/generate_boa_data.py`
Génère un **jeu de données synthétique** réaliste (profils, absences, évaluations…) pour développer
et démontrer le système sans données réelles confidentielles.

### 4.5 `src/models/rag_retrieval.py`
Logique **RAG** : interroge l'historique MLflow pour récupérer les meilleures configurations
passées et accélérer/améliorer les entraînements futurs.

### 4.6 `src/alerts/email_sender.py`
Construction et envoi des emails d'alerte (cas critiques, alertes département).

---

## 5. L'orchestration — `dags/` (Airflow)

### 5.1 `dags/rps_monthly_pipeline.py` — Le pipeline mensuel
C'est le **DAG Airflow** central. Il s'exécute automatiquement chaque mois (cron configurable,
lu en base via `pipeline_schedule_config`). Architecture en **2 phases parallèles** :

**PHASE A — Prédiction (avec le champion ACTUEL)**
1. `promote_candidate` — promeut le candidat du mois précédent en champion de production.
2. `extract_data` — extrait les données RH de PostgreSQL.
3. `predict_current` — **prédit** avec le champion actuel (*avant tout ré-entraînement → anti data leakage*).
4. `send_alerts` — envoie les alertes email pour les cas Élevé/Critique.
5. `signal_dashboard` — signale au dashboard que de nouvelles données sont prêtes.

**PHASE B — Entraînement (sur les mêmes données, en parallèle)**
6. `preprocess_for_training` — preprocessing + split train/test.
7. `rag_retrieve` — récupère les meilleures runs MLflow passées.
8. `train_models` — entraîne les 10 modèles + tracking MLflow.
9. `compare_and_register` — compare le nouveau modèle au champion ; si meilleur (AUC), il est
   enregistré comme **candidat**.
10. `notify_new_champion` — notifie l'équipe si un nouveau champion émerge.

> 🔑 **Principe MLOps important** : le nouveau modèle n'est **jamais déployé immédiatement**. Il
> devient « candidat » et n'est promu en production qu'**au cycle suivant** (étape 1). Cela évite
> le data leakage et garantit la traçabilité.

### 5.2 `dags/utils/db_utils.py`
Fonctions d'accès BDD côté pipeline : `extract_master_data()`, `save_predictions()`,
`get_current_champion()`, `promote_candidate_to_champion()`, `save_champion()`,
`log_pipeline_run()`, `log_alert()`, `get_engine()`.

### 5.3 `dags/utils/mlflow_utils.py`
Intégration **MLflow** : `log_model_run()` (log d'un modèle + métriques + params),
`get_production_model()` (charge le champion), `register_champion()`, `rag_retrieve_best_params()`.

### 5.4 `dags/utils/email_utils.py`
Construction des emails HTML : `send_employee_alert()`, `send_dept_alert()`, `send_champion_alert()`.

---

## 6. Le dashboard — `dashboard/` (Streamlit)

Application web destinée aux **RH**. Authentification par rôle (admin / RH senior / RH / viewer),
multilingue (FR / EN / AR), mode sombre.

### 6.1 Fichiers de base
| Fichier | Rôle |
|---|---|
| [dashboard/app.py](dashboard/app.py) | **Point d'entrée**. Gère l'authentification, la sidebar/navigation, les permissions par page, le mode sombre, et charge dynamiquement la page sélectionnée. Contient aussi le dialogue **Assistant IA** flottant. |
| [dashboard/auth.py](dashboard/auth.py) | Logique de connexion (`check_password`, `logout`). |
| [dashboard/db_connector.py](dashboard/db_connector.py) | **Couche d'accès aux données**. Connexion PostgreSQL avec reconnexion auto + toutes les fonctions `fetch_*` (avec cache). **Toutes filtrent `attrition = 0`** (effectif actif). |
| [dashboard/i18n.py](dashboard/i18n.py) | Traductions (FR/EN/AR). |
| [dashboard/ai_assistant.py](dashboard/ai_assistant.py) | **Assistant IA Text-to-SQL** (voir §7). |

### 6.2 Les pages — `dashboard/_views/`
| Page (fichier) | Contenu |
|---|---|
| [overview.py](dashboard/_views/overview.py) | **Tableau de bord** : KPIs globaux (effectif suivi, critiques, score moyen), graphiques de répartition et d'évolution. |
| [employees.py](dashboard/_views/employees.py) | **Employés à Risque** : liste filtrable + fiche détaillée avec causes RH expliquées. |
| [alerts.py](dashboard/_views/alerts.py) | **Alertes** : cas Élevé/Critique du cycle courant. |
| [model_tracking.py](dashboard/_views/model_tracking.py) | **Performance IA** : historique des champions, métriques (AUC, F1…). |
| [pipeline_status.py](dashboard/_views/pipeline_status.py) | **Suivi Pipeline** : état des exécutions Airflow. |
| [hierarchy.py](dashboard/_views/hierarchy.py) | **Analyse hiérarchique** : risque par pôle/direction/département. |
| [import_hr.py](dashboard/_views/import_hr.py) | **Import HR** : import des données mensuelles via Excel. |
| [admin_config.py](dashboard/_views/admin_config.py) | **Configuration** : gestion des utilisateurs, permissions, planning du pipeline. |
| [assistant.py](dashboard/_views/assistant.py) | Page **Assistant** plein écran (chat + suggestions). |

### 6.3 Données affichées
Le fichier clé est [db_connector.py](dashboard/db_connector.py). Quelques fonctions notables :
- `fetch_overview_data()` — prédictions du dernier cycle (actifs).
- `fetch_employees_data()` — liste complète + indicateurs RPS bruts pour expliquer les causes.
- `fetch_risk_vs_normal()` — compare population à risque vs normale avec **seuils adaptatifs**
  (percentiles p75/p90 calculés dynamiquement — pas de valeur magique en dur).
- `fetch_model_champions()`, `fetch_pipeline_runs()`, `fetch_department_stats()`.

---

## 7. L'assistant IA conversationnel — `dashboard/ai_assistant.py`

C'est un assistant **Text-to-SQL** : le RH pose une question en langage naturel
(« Combien d'employés à risque critique ? »), et l'IA :
1. décide si elle doit interroger la base (`query_database`) ou répondre directement,
2. **génère elle-même la requête SQL** (sécurisée : SELECT/WITH uniquement, voir `_safe_sql`),
3. exécute la requête via `_run_query`,
4. formule une réponse naturelle avec les chiffres réels.

Points techniques :
- **Double fournisseur** auto-détecté : **Groq** (Llama 3.3 70B, gratuit) ou **Anthropic Claude**
  (Haiku). Voir `_detect_provider()`.
- **Tool-use / function calling** : le modèle appelle l'outil `query_database` (boucle max 3
  allers-retours).
- **Garde-fou SQL** : `_safe_sql()` interdit INSERT/UPDATE/DELETE/DROP… (lecture seule).
- **Prompt système** (`SYSTEM_PROMPT`) : contient le schéma de la base, les règles métier, et
  désormais la **règle effectif** (filtrer `attrition = 0` par défaut → cohérence avec le dashboard).
- Si aucune clé API n'est configurée, la page [assistant.py](dashboard/_views/assistant.py) bascule
  sur un **moteur de réponse local** (fallback à base de mots-clés).

> 🛠️ **Correction apportée** : avant, l'assistant répondait « 11 072 employés » (toute la table,
> partis inclus), ce qui contredisait le dashboard (4 711 actifs). Le `SCHEMA_CONTEXT` a été
> enrichi d'une règle imposant le filtre `attrition = 0` par défaut.

---

## 8. L'ETL d'import HR — `etl_hr/`

Pipeline d'**ingestion des données RH mensuelles** (fichiers Excel → PostgreSQL) :
| Fichier | Rôle |
|---|---|
| `etl_hr/main.py` | Orchestrateur de l'import. |
| `etl_hr/mapping.py` | Correspondance colonnes Excel → colonnes BDD. |
| `etl_hr/db.py` | Écriture en base. |
| `etl_hr/generate_demo_excel.py` | Génère un Excel de démo. |
| `etl_hr/generate_monthly_excel.py` | Génère le fichier mensuel type. |
| `etl_hr/recompute_causes.py` | Recalcule les causes RH a posteriori. |

(Branché sur la page [import_hr.py](dashboard/_views/import_hr.py).)

---

## 9. Tests & vérification — `tests/`, `dags/`
- `tests/test_preprocessing.py` — tests unitaires du preprocessing.
- `tests/test_models.py` — tests des modèles.
- `dashboard/test_docker.py` — vérifie l'environnement conteneurisé.
- `dags/test_model_internal.py`, `dags/check_model_internal.py` — vérifications internes du pipeline.

---

## 10. Récapitulatif des technologies (pour les questions du jury)

| Domaine | Technologie |
|---|---|
| Langage | Python |
| Base de données | PostgreSQL 15 |
| ML | scikit-learn, XGBoost, LightGBM, imbalanced-learn (SMOTE) |
| MLOps / tracking | **MLflow** (+ MinIO pour les artefacts S3) |
| Orchestration | **Apache Airflow** (DAG mensuel) |
| Interface | **Streamlit** |
| IA conversationnelle | **Groq (Llama 3.3)** / **Anthropic Claude** + tool-use SQL |
| Conteneurisation | **Docker / Docker Compose** |
| Exposition / démo | ngrok, pgAdmin |

### Les 5 messages forts à retenir pour la soutenance
1. **MLOps niveau 2 complet** : pipeline automatisé, ré-entraînement mensuel, registre de modèles,
   comparaison champion/challenger automatique.
2. **Anti data leakage** : on prédit avec l'ancien champion, on entraîne en parallèle, on ne déploie
   qu'au cycle suivant.
3. **Explicabilité (XAI)** : chaque score est accompagné de causes RH en langage humain.
4. **Ancrage scientifique** : indicateurs fondés sur Karasek, Siegrist ERI, Maslach, INRS.
5. **Accessibilité métier** : dashboard + assistant IA Text-to-SQL → le RH interroge ses données
   sans savoir coder.

---

*Document généré pour la soutenance PFE — Plateforme RPS Bank of Africa.*
