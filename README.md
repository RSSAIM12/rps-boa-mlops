# Pipeline MLOps RPS — Bank of Africa

Un système MLOps de bout-en-bout pour la prédiction des Risques Psychosociaux (RPS) et du risque d'attrition, conçu spécifiquement pour le contexte RH de Bank of Africa.

Ce projet génère 6000 profils d'employés synthétiques réalistes et exécute un pipeline mensuel automatisé qui **sépare strictement l'inférence (avec le modèle en production) et l'entraînement de nouveaux modèles (pour éviter le data leakage)**.

---

## 🏗️ Architecture

- **PostgreSQL** : Stockage des données RH (employés, absences, évaluations) et des résultats de prédictions.
- **MLflow & MinIO (S3)** : Suivi des expérimentations (Tracking) et registre des modèles (Model Registry).
- **Airflow** : Orchestration du pipeline mensuel (DAG `rps_boa_monthly_pipeline`).
- **Streamlit** : Tableau de bord professionnel interactif.
- **Système d'Alertes** : Envoi de rapports et d'alertes par email (via SMTP).

---

## 🚀 Démarrage rapide

### 1. Prérequis
- Docker et Docker Compose installés et lancés.
- (Optionnel) Un compte email avec mot de passe d'application pour tester l'envoi SMTP (à configurer dans `.env`).

### 2. Démarrage des conteneurs
Dans un terminal, à la racine du projet, lancez :
```bash
docker-compose up -d --build
```
Attendez environ 1 à 2 minutes pour que tous les services (notamment la base de données et l'initialisation Airflow) démarrent correctement.

### 3. Génération des données (Seed)
Une fois les conteneurs prêts, générez les 6000 employés synthétiques (à faire **une seule fois**) :
```bash
docker-compose exec airflow-scheduler python /opt/airflow/init_scripts/seed_data.py
```

### 4. Accès aux Interfaces
- **Tableau de Bord (Streamlit)** : [http://localhost:8501](http://localhost:8501)
- **Airflow** : [http://localhost:8080](http://localhost:8080) *(User: `admin` / Password: `admin123`)*
- **MLflow** : [http://localhost:5000](http://localhost:5000)

---

## 🔄 Comment tester le Pipeline Airflow ?

Le DAG est programmé pour tourner tous les mois (`@monthly`), mais vous pouvez le forcer manuellement :

1. Allez sur **Airflow** ([http://localhost:8080](http://localhost:8080)).
2. Activez le DAG `rps_boa_monthly_pipeline` (bouton toggle à gauche).
3. Cliquez sur le bouton "Play" (Trigger DAG) à droite.

**Que fait le DAG exactement ?**
1. **Extraction** des données PostgreSQL.
2. **Prédiction** avec le modèle champion *actuel* (sauvegarde en BDD et envoi d'alertes emails).
3. **Entraînement en parallèle** :
   - Récupération des meilleurs hyperparamètres historiques via **RAG** sur MLflow.
   - Entraînement de 10 modèles (Random Forest, XGBoost, etc.)
   - Comparaison avec le champion actuel.
   - Si un modèle est meilleur, il devient "candidat" et sera promu "champion" au **cycle suivant**.

---

## 💡 Configuration des Emails

Pour recevoir les alertes RPS et les notifications de nouveaux modèles, éditez le fichier `.env` :

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=votre.email@gmail.com
SMTP_PASSWORD=votre_mot_de_passe_d_application
SMTP_FROM=votre.email@gmail.com
ALERT_RECIPIENTS=destinataire1@bankofafrica.ma,destinataire2@gmail.com
```
*(Note : Pour Gmail, vous devez créer un "App Password" dans les paramètres de sécurité de votre compte).*

---

## 📂 Structure du projet

* `docker-compose.yml` : Configuration de l'infrastructure Docker.
* `init_scripts/` : Scripts de création (DB) et de remplissage (Seed).
* `dags/` : Fichiers Airflow et utilitaires (connexion DB, emails, MLflow).
* `src/` : Code métier Machine Learning (preprocessing, train, predict).
* `dashboard/` : Application web interactive Streamlit.
* `mlflow/` & `airflow/` : Dockerfiles spécifiques.
