# 📋 BOA RPS - Implémentation Complète Détaillée

## Document de référence pour présentation PowerPoint

---

## 🎯 TABLE DES MATIÈRES

1. [Contexte et Problématique](#1-contexte-et-problématique)
2. [Choix Technologiques](#2-choix-technologiques)
3. [Architecture du Système](#3-architecture-du-système)
4. [Dashboard Streamlit - Détails](#4-dashboard-streamlit---détails)
5. [Système d'Authentification](#5-système-dauthentification)
6. [Support Multilingue (i18n)](#6-support-multilingue-i18n)
7. [Design UI/UX](#7-design-uiux)
8. [Assistant IA Conversationnel](#8-assistant-ia-conversationnel)
9. [Pipeline Airflow](#9-pipeline-airflow)
10. [Modèles de Machine Learning](#10-modèles-de-machine-learning)
11. [Base de Données](#11-base-de-données)
12. [Sécurité et Permissions](#12-sécurité-et-permissions)
13. [Déploiement](#13-déploiement)
14. [Tests et Validation](#14-tests-et-validation)
15. [Métriques et KPIs](#15-métriques-et-kpis)

---

## 1. CONtexte ET PROBLÉMATIQUE

### 1.1 Problème Métier

| Aspect | Description |
|--------|-------------|
| **Enoncé du problème** | Bank of Africa (BOA) doit gérer et prévenir les risques psychosociaux (RPS) de ses employés |
| **Enjeux** | Santé mentale des employés, turnover, productivité, conformité réglementaire |
| **Objectif** | Développer un système intelligent pour identifier, suivre et prédire les risques |

### 1.2 Solution Proposée

- **Dashboard interactif** pour visualiser les données RH
- **Modèles prédictifs** pour anticiper les risques
- **Automatisation** via pipelines Airflow
- **Accessibilité** multilingue (FR/EN/AR)
- **Sécurité** avec rôles et permissions

### 1.3 Parties Prenantes

| Rôle | Description | Besoins |
|------|-------------|---------|
| **Admin Système** | IT/DevOps | Surveillance technique, pipelines, modèles |
| **Responsable RH** | DRH, Managers RH | Vue sur les employés, analyses, exports |
| **Direction** | Management | KPIs stratégiques, rapports |

---

## 2. CHOIX TECHNOLOGIQUES

### 2.1 Stack Technique

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND                                │
├─────────────────────────────────────────────────────────────────┤
│  Streamlit 1.29+                                                │
│  ├── Raison: Cadre Python rapide pour dashboards data            │
│  ├── Alternative écartée: Dash (trop complexe pour ce cas)      │
│  ├── Alternative écartée: Flask + Plotly (trop de dev needed)   │
│  └── Avantages: Hot-reload, composants riches, intégration ML   │
│                                                                 │
│  Plotly 5.18+                                                   │
│  ├── Raison: Graphiques interactifs, exportables                 │
│  └── Types: Pie, Bar, Line, Sunburst, Treemap                  │
│                                                                 │
│  CSS Personnalisé                                               │
│  ├── Variables CSS pour theming                                 │
│  └── Glassmorphism pour cartes modernes                         │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                         BACKEND / DATA                          │
├─────────────────────────────────────────────────────────────────┤
│  Python 3.10+                                                   │
│  ├── Écosystème riche pour ML et data                           │
│  └── Bibliothèques: pandas, numpy, scikit-learn, xgboost        │
│                                                                 │
│  Apache Airflow 2.8+                                            │
│  ├── Orchestration des pipelines de données                     │
│  ├── Planification mensuelle (jour ouvré)                       │
│  ├── Monitoring via UI intégrée                                 │
│  └── Alternatives: Prefect, Dagster, cron Python               │
│                                                                 │
│  MLflow 2.10+                                                   │
│  ├── Expérimentation et tracking des modèles                    │
│  ├── Registro dei modelli (Model Registry)                      │
│  └── Comparaison des runs                                      │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                         BASE DE DONNÉES                         │
├─────────────────────────────────────────────────────────────────┤
│  SQL Server / PostgreSQL                                        │
│  ├── Source: ERP/SAP RH de la banque                            │
│  ├── Stockage: Features et résultats                            │
│  └── Choix: JDBC/ODBC via adodbapi (Windows)                    │
│                                                                 │
│  SQLite (Développement)                                        │
│  ├── Données générés pour tests                                 │
│  └── Facilite le développement local                           │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                         INFRASTRUCTURE                          │
├─────────────────────────────────────────────────────────────────┤
│  Docker + Docker Compose                                        │
│  ├── Isolation des services                                     │
│  ├── Portabilité entre environnements                           │
│  └── Configuration reproductible                                │
│                                                                 │
│  Option Cloud: Azure ML, AWS SageMaker (future)                │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 Justification des Choix

| Choix | Raison | Pourquoi pas autre chose |
|-------|--------|---------------------------|
| **Streamlit** | Rapidité de développement, code Python pur | Dash trop PyComplex, Flask + HTML trop long |
| **Plotly** | Interactivité native, responsive | Chart.js trop de JS, matplotlib pas interactif |
| **Airflow** | Standard industriel, communauté large | Prefect plus récent mais moins mature |
| **MLflow** | Intégration facile, gratuit, open-source | Weights & Biases payant, pas d'hébergement propre |
| **XGBoost** | Performance, explicabilité | PyTorch trop lourd, Random Forest moins précis |

---

## 3. ARCHITECTURE DU SYSTÈME

### 3.1 Vue d'Ensemble

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              UTILISATEURS                                    │
│                    Admin                  Responsable RH                     │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         🖥️ DASHBOARD STREAMLIT                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Overview    │  │  Hiérarchie   │  │  Employés   │  │  Assistant   │     │
│  │  Dashboard   │  │  Analyse      │  │  Gestion    │  │  IA          │     │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘     │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │  Authentification  │  i18n (FR/EN/AR)  │  Thème Clair/Sombre         │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 │ Lecture données
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         📊 BASE DE DONNÉES                                  │
│                    SQLite / SQL Server / PostgreSQL                         │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                    ┌────────────┴────────────┐
                    │                         │
                    ▼                         ▼
┌────────────────────────────────┐  ┌────────────────────────────────────────────┐
│     🔄 AIRFLOW DAGs           │  │          🤖 MLflow                        │
│  ┌────────────────────────┐  │  │  ┌────────────────────────────────────┐   │
│  │  rps_monthly_pipeline   │  │  │  │  Expériment Tracking              │   │
│  │  ┌─────────┐ ┌───────┐  │  │  │  │  - Runs, Metrics, Params          │   │
│  │  │Extract  │ │Transf.│  │  │  │  └────────────────────────────────────┘   │
│  │  └────┬────┘ └───┬───┘  │  │  │  ┌────────────────────────────────────┐   │
│  │       │          │       │  │  │  │  Model Registry                   │   │
│  │       └────┬─────┘       │  │  │  │  - XGBoost v1.2, RandomForest v1.1  │   │
│  │            ▼             │  │  │  └────────────────────────────────────┘   │
│  │  ┌──────────────────┐   │  │  └────────────────────────────────────────────┘
│  │  │      Train       │───┼──┼────────────────────────────────────────────┐
│  │  │   XGBoost Model   │   │  │                                            │
│  │  └──────────────────┘   │  │                                            │
│  │            │             │  │                                            │
│  │  ┌─────────┴─────────┐   │  │                                            │
│  │  │ Evaluate │ Alert  │   │  │                                            │
│  │  └─────────┘─────────┘   │  │                                            │
│  └──────────────────────────┘  │                                            │
└─────────────────────────────────┘                                            │
                                                                              │
┌─────────────────────────────────────────────────────────────────────────────┐
│                         📧 SYSTÈME D'ALERTES                                │
│  Email automatique si seuil critique dépassé                               │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 3.2 Flux de Données

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   SAP/ERP   │───▶│   Extract   │───▶│  Transform  │───▶│    Load     │
│      RH     │    │   (Airflow) │    │ (Python)    │    │  (SQLite)   │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
                                                              │
                                                              │ Lecture
                                                              ▼
                                                       ┌─────────────┐
                                                       │  Dashboard   │
                                                       │  Streamlit   │
                                                       └─────────────┘
```

---

## 4. DASHBOARD STREAMLIT - DÉTAILS

### 4.1 Structure des Fichiers

```
dashboard/
├── app.py                      ⭐ Point d'entrée principal
│   ├── Configuration page (layout, titre, icône)
│   ├── Session state initialization
│   ├── CSS loading
│   ├── Theme switching (dark/light)
│   ├── Floating AI assistant (HTML/JS injecté)
│   ├── Sidebar navigation
│   └── Language selector
│
├── auth.py                     🔐 Authentification
│   ├── USERS = {...} (dict users with roles)
│   ├── check_password() → boolean
│   └── logout() → clear session
│
├── i18n.py                     🌐 Traductions
│   ├── TRANSLATIONS dict (fr, en, ar)
│   └── translate(lang, key, *args) → string
│
├── db_connector.py             💾 Connexion base de données
│   ├── fetch_overview_data() → DataFrame
│   ├── fetch_employees_data() → DataFrame
│   └── fetch_pipeline_status() → dict
│
├── _views/                     📄 Pages du dashboard
│   ├── overview.py             Vue d'ensemble + KPIs
│   ├── hierarchy.py            Analyse hiérarchique Sunburst
│   ├── employees.py            Liste employés + filtres
│   ├── model_tracking.py       Performance modèles ML
│   ├── pipeline_status.py      État des DAGs Airflow
│   ├── admin_config.py         Configuration admin
│   └── alerts.py               Gestion des alertes
│
└── assets/
    ├── style.css               Styles CSS personnalisés
    └── boa_logo.png            Logo Bank of Africa
```

### 4.2 Configuration Streamlit (app.py)

```python
st.set_page_config(
    page_title="BOA RPS | Bank of Africa",  # Titre de l'onglet
    page_icon="🏦",                          # Icône emoji
    layout="wide",                           # Layout large (full width)
    initial_sidebar_state="expanded"         # Sidebar ouverte par défaut
)
```

**Pourquoi ces choix :**
- `layout="wide"` : Optimise l'espace pour les graphiques (les dashboards data ne nécessitent pas le narrow)
- `initial_sidebar_state="expanded"` : La navigation est visible immédiatement

### 4.3 Session State

```python
# Variables persistantes dans la session utilisateur
st.session_state.language = "fr"    # Langue sélectionnée
st.session_state.dark_mode = False  # Thème (défaut: clair)
st.session_state.chat_open = False   # Chat IA ouvert/fermé
st.session_state.messages = []       # Historique du chat
st.session_state.current_page = ... # Page active
```

**Pourquoi le Session State :**
- Streamlit re-exécute le script à chaque interaction
- Le session state permet de **persister** les valeurs entre les re-runs
- Essentiel pour : langue, thème, page active, authentification

---

## 5. SYSTÈME D'AUTHENTIFICATION

### 5.1 Structure (auth.py)

```python
USERS = {
    "admin": {
        "password": "admin123",           # En prod: hash bcrypt!
        "role": "admin",
        "label": "Administrateur Système",
        "pages": ["overview", "pipeline", "models", "config"]
    },
    "rh": {
        "password": "rh123",
        "role": "rh_manager",
        "label": "Responsable Ressources Humaines",
        "pages": ["overview", "employees", "hierarchy", "assistant"]
    }
}
```

### 5.2 Flux d'Authentification

```
┌─────────────┐
│  Ouverture  │
│  Dashboard  │
└──────┬──────┘
       │
       ▼
┌─────────────────┐     Non      ┌─────────────┐
│ check_password()│─────────────▶│  Afficher   │
│   appelé?       │              │   Login      │
└────────┬────────┘              └─────────────┘
         │ Oui
         ▼
┌─────────────────┐
│  Vérification   │
│  credentials    │
└────────┬────────┘
         │
    ┌────┴────┐
    │ Valide? │
    └────┬────┘
     Non │    Oui
         │    │
         ▼    ▼
┌──────────┐ ┌──────────┐
│ Message  │ │ Stocker  │
│ erreur   │ │ session  │
│ + login  │ │ + pages  │
└──────────┘ └──────────┘
              │
              ▼
         ┌──────────┐
         │ Dashboard │
         │ Principal │
         └──────────┘
```

### 5.3 Protection des Pages

```python
def require_role(allowed_roles):
    """Décorateur pour protéger les pages"""
    def wrapper():
        if st.session_state.get('role') not in allowed_roles:
            st.error("Accès non autorisé")
            st.stop()
    return wrapper
```

### 5.4 Choix de Sécurité

| Aspect | Implémentation | Alternative future |
|--------|----------------|-------------------|
| **Stockage mdp** | Texte brut (démo) | bcrypt avec salt |
| **Session** | Streamlit state | JWT tokens |
| **HTTPS** | Non (local) | Obligatoire en prod |
| **Rate limiting** | Non | Ajout Fail2ban |
| **Audit log** | Non | Table SQL dédiée |

---

## 6. SUPPORT MULTILINGUE (i18n)

### 6.1 Structure des Traductions (i18n.py)

```python
TRANSLATIONS = {
    "fr": {
        # Common
        "app_title": "Système Intelligent RPS",
        "login": "Se connecter",
        "logout": "Déconnexion",
        
        # Navigation
        "dashboard": "📊 Tableau de Bord",
        "employees_list": "👥 Liste des Employés",
        
        # ... 180+ clés
    },
    "en": { /* English */ },
    "ar": { /* العربية */ }
}
```

### 6.2 Fonction de Traduction

```python
def translate(lang, key, *args, **kwargs):
    """
    Retourne la traduction pour une clé donnée
    - lang: 'fr', 'en', ou 'ar'
    - key: clé de traduction
    - *args: pour format() Python style {}
    
    Exemple:
        translate('fr', 'employees_count_response', 150)
        → "Il y a actuellement 150 employés suivis..."
    """
    text = TRANSLATIONS.get(lang, TRANSLATIONS['fr']).get(key, key)
    if args:
        return text.format(*args)
    return text
```

### 6.3 Utilisation dans le Code

```python
# Helper court pour les templates
def t(key, *a, **kw):
    return translate(st.session_state.language, key, *a, **kw)

# Exemples d'utilisation
st.title(t('app_title'))           # "Système Intelligent RPS"
st.button(t('login'))              # "Se connecter"
t('employees_count_response', 150) # "Il y a actuellement 150 employés..."
```

### 6.4 Sélecteur de Langue dans le Dashboard

```python
# 3 boutons dans la sidebar
col1, col2, col3 = st.columns(3)

# Drapeau + code langue
langs = [("fr", "🇫🇷", "FR"), ("en", "🇬🇧", "EN"), ("ar", "🇸🇦", "ع")]

for code, flag, label in langs:
    if st.button(f"{flag} {label}", key=f"lang_{code}"):
        st.session_state.language = code
        st.rerun()
```

### 6.5 Support RTL (Arabe)

```python
# Quand l'arabe est sélectionné
if st.session_state.language == "ar":
    st.markdown("<style>body{direction: RTL;}</style>", unsafe_allow_html=True)
```

### 6.6 Nombre de Traductions

| Langue | Nombre de clés | Status |
|--------|----------------|--------|
| 🇫🇷 Français | 180+ | ✅ Complet |
| 🇬🇧 Anglais | 180+ | ✅ Complet |
| 🇸🇦 Arabe | 180+ | ✅ Complet |

---

## 7. DESIGN UI/UX

### 7.1 Palette de Couleurs BOA

```css
/* Couleurs principales Bank of Africa */
:root {
    /* Bleu BOA */
    --boa-primary: #0033a0;        /* Bleu principal */
    --boa-primary-light: #1a4fce;  /* Bleu clair */
    --boa-primary-dark: #001b5c;  /* Bleu foncé */
    
    /* Or BOA */
    --boa-accent: #c6a350;        /* Or accent */
    --boa-accent-light: #e0c278;  /* Or clair */
    --boa-accent-dark: #8b7434;   /* Or foncé */
}
```

### 7.2 Thème Clair vs Sombre

```css
/* ==================== */
/* LIGHT MODE (Défaut)  */
/* ==================== */
[data-theme="light"] {
    --bg-main: #f8f9fa;
    --bg-card: #ffffff;
    --bg-sidebar: #f3f5f7;
    --text-main: #1a202c;
    --text-muted: #718096;
    --border: rgba(0, 51, 160, 0.1);
}

/* ==================== */
/* DARK MODE            */
/* ==================== */
[data-theme="dark"] {
    --bg-main: #0f172a;
    --bg-card: rgba(30, 41, 59, 0.7);
    --bg-sidebar: #0a0f1d;
    --text-main: #f8fafc;
    --text-muted: #94a3b8;
    --border: rgba(255, 255, 255, 0.1);
}
```

### 7.3 Effet Glassmorphism

```css
.clean-card {
    background: var(--bg-card);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid var(--border);
    border-radius: 16px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}
```

**Pourquoi Glassmorphism :**
- Look moderne et premium
- Transparence subtile → sens de profondeur
- Se marie bien avec les graphiques colorés

### 7.4 Typographie

| Élément | Font | Weight | Size |
|---------|------|--------|------|
| H1 | Inter | 700 | 2.25rem |
| H2 | Inter | 700 | 1.875rem (couleur or) |
| H3 | Inter | 700 | 1.5rem |
| Body | Inter | 400 | 14px |
| Small | Inter | 400 | 12px |

### 7.5 Composants UI

#### KPI Cards
```
┌──────────────────────────────┐
│  [Icon]              KPI     │
│  ──────────────────────────  │
│  Titre en gris (uppercase)   │
│  Valeur grande (bold)        │
└──────────────────────────────┘
```
- Bordure haute colorée selon le type (success/warning/danger/info)
- Icône à droite pour identification rapide

#### Badges de Risque

| Niveau | Couleur | Gradient CSS |
|--------|---------|--------------|
| Critique | 🔴 Rouge | `linear-gradient(135deg, #ef4444, #dc2626)` |
| Élevé | 🟠 Orange | `linear-gradient(135deg, #f97316, #ea580c)` |
| Modéré | 🟡 Jaune | `linear-gradient(135deg, #eab308, #ca8a04)` |
| Faible | 🟢 Vert | `linear-gradient(135deg, #22c55e, #16a34a)` |

---

## 8. ASSISTANT IA CONVERSATIONNEL

### 8.1 Architecture

```python
# Injecté via HTML/JS dans Streamlit
def render_floating_assistant():
    """Génère le HTML/CSS/JS du chatbot"""
    
    # 1. Messages de salutation par langue
    greet = {...}
    
    # 2. Questions rapides suggérées
    quick_q = {...}
    
    # 3. Moteur de réponses (pattern matching)
    responses_js = """
    function getResponse(msg, lang) {
        // Analyse du message
        if (msg.toLowerCase().includes('risque')) {
            return "Réponse sur les risques...";
        }
        // ... autres patterns
    }
    """
    
    # 4. Interface HTML complète
    assistant_html = f"""..."""
    st.markdown(assistant_html, unsafe_allow_html=True)
```

### 8.2 Flux de Conversation

```
┌─────────────────────────────────────┐
│         BOA Assistant               │
├─────────────────────────────────────┤
│  ┌─────────────────────────────┐   │
│  │ 🤖 Salutation initiale       │   │
│  └─────────────────────────────┘   │
│                                     │
│  ┌─────────────────────────────┐   │
│  │ 👤 Question utilisateur     │   │
│  └─────────────────────────────┘   │
│                                     │
│  ┌─────────────────────────────┐   │
│  │ ⏳ Analyse en cours...      │   │
│  └─────────────────────────────┘   │
│                                     │
│  ┌─────────────────────────────┐   │
│  │ 🤖 Réponse IA               │   │
│  └─────────────────────────────┘   │
└─────────────────────────────────────┘
```

### 8.3 Patterns de Réponses

| Mot-clé | Réponse FR |
|---------|------------|
| `risque` | "Les employés à risque nécessitent une attention immédiate..." |
| `critique` | "Les situations critiques sont les plus urgentes..." |
| `département` | "Vous pouvez analyser par Pôle, Région, Direction..." |
| `score` | "Le score psychosocial mesure le niveau de stress (0-100)..." |
| `export` | "Vous pouvez exporter en PDF depuis la page Employés..." |
| `modèle` | "Le modèle IA analyse les données mensuellement..." |

### 8.4 Questions Rapides

```python
quick_q = {
    "fr": [
        "📊 Employés à risque?",
        "⚠️ Situations critiques?",
        "🏢 Quel département?",
        "📈 Score moyen?"
    ],
    "en": [...],
    "ar": [...]
}
```

### 8.5 Choix Techniques

| Aspect | Choix | Raison |
|--------|-------|--------|
| **Implémentation** | HTML/JS injecté | Pas de package externe |
| **Pas d'API externe** | Pattern matching | Confidentialité données RH |
| **Mémoire** | Session Streamlit | Persistance pendant la session |
| **Position** | Fixed bottom-left | Accessibilité main droite |

---

## 9. PIPELINE AIRFLOW

### 9.1 Structure du DAG

```python
# dags/rps_monthly_pipeline.py

from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'boa_rps',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'retries': 2,
    'retry_delay': timedelta(minutes=15),
}

with DAG(
    'rps_monthly_pipeline',
    default_args=default_args,
    schedule_interval='0 6 1 * *',  # 1er du mois à 6h
    catchup=False,
    tags=['rps', 'ml', 'monthly'],
) as dag:
    
    # 1. Extract
    extract_data = PythonOperator(
        task_id='extract_from_sap',
        python_callable=extract_from_sap
    )
    
    # 2. Transform
    transform_data = PythonOperator(
        task_id='transform_features',
        python_callable=transform_features
    )
    
    # 3. Load
    load_data = PythonOperator(
        task_id='load_to_database',
        python_callable=load_to_database
    )
    
    # 4. Train
    train_model = PythonOperator(
        task_id='train_model',
        python_callable=train_model
    )
    
    # 5. Evaluate
    evaluate_model = PythonOperator(
        task_id='evaluate_model',
        python_callable=evaluate_model
    )
    
    # 6. Alert (conditionnel)
    send_alerts = PythonOperator(
        task_id='send_alerts',
        python_callable=send_alerts,
        trigger_rule='all_done'
    )
    
    # Ordre d'exécution
    extract_data >> transform_data >> load_data >> train_model >> evaluate_model >> send_alerts
```

### 9.2 Planification

```python
schedule_interval='0 6 1 * *'
```

| Champ | Valeur | Signification |
|-------|--------|---------------|
| Minute | 0 | À l'heure précise |
| Heure | 6 | 6h du matin |
| Jour | 1 | 1er du mois |
| Mois | * | Tous les mois |
| Jour semaine | * | N'importe quel jour |

### 9.3 Tâches Détaillées

#### Extract (Extraction)
```python
def extract_from_sap():
    """Récupère les données depuis SAP/ERP RH"""
    # Connexion ODBC/JDBC
    # SELECT employes, RH_data, historique
    # Retourne DataFrame
```

#### Transform (Transformation)
```python
def transform_features(df):
    """Feature engineering"""
    # 1. Nettoyage des données
    # 2. Calcul des features
    #    - anciennete_jours
    #    - score_age_risk
    #    - ratio_heures_sup
    # 3. Encodage des variables catégorielles
    # 4. Normalisation
    return processed_df
```

#### Load (Chargement)
```python
def load_to_database(df):
    """Stocke les features en base"""
    # INSERT INTO features_table
    # UPDATE monthly_history
```

#### Train (Entraînement)
```python
def train_model():
    """Entraîne le modèle XGBoost"""
    # 1. Chargement des données
    # 2. Split train/test (80/20)
    # 3. Entraînement XGBoost
    # 4. Log vers MLflow
    # 5. Enregistrement modèle
```

#### Evaluate (Évaluation)
```python
def evaluate_model():
    """Évalue les performances"""
    # 1. Prédictions sur test set
    # 2. Calcul métriques:
    #    - AUC-ROC
    #    - F1-Score
    #    - Accuracy
    #    - Precision/Recall
    # 3. Comparaison avec version précédente
    # 4. Log MLflow
```

#### Alert (Alertes)
```python
def send_alerts():
    """Envoie des alertes si seuils dépassés"""
    # 1. Vérifier % employés à risque
    # 2. Si > seuil critique:
    #    - Email à RH
    #    - Notification dashboard
```

### 9.4 Monitoring Airflow

```
┌─────────────────────────────────────────────────────────────────┐
│                    AIRFLOW - DAG VIEW                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  rps_monthly_pipeline                                           │
│  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐   │
│  │ ✅   │  │ ✅   │  │ ✅   │  │ ✅   │  │ ✅   │  │ ✅   │   │
│  │Extract│─▶│Trans.│─▶│Load │─▶│Train │─▶│Eval  │─▶│Alert │   │
│  └──────┘  └──────┘  └──────┘  └──────┘  └──────┘  └──────┘   │
│                                                                  │
│  Last run: 2024-01-01 06:00:00 | Duration: 45 min | State: success│
└─────────────────────────────────────────────────────────────────┘
```

---

## 10. MODÈLES DE MACHINE LEARNING

### 10.1 Algorithmes Supportés

| Modèle | Type | Usage | Avantages |
|--------|------|-------|-----------|
| **XGBoost** | Gradient Boosting | Prédiction principale | Haute performance, explicabilité |
| **RandomForest** | Ensemble | Comparaison/validation | Robuste, peu d'hyperparamètres |
| **LogisticRegression** | Linéaire | Baseline | Interprétable, rapide |

### 10.2 Features Utilisées

```python
FEATURES = [
    # Données professionnelles
    'anciennete_jours',      # Ancienneté dans l'entreprise
    'poste_niveau',           # Niveau hiérarchique (1-5)
    'departement_encoded',    # Département (LabelEncoder)
    'pole_encoded',           # Pôle (Nord, Sud, Est, Ouest, etc.)
    
    # Données personnelles
    'age',                    # Âge de l'employé
    'genre_encoded',          # M/F (LabelEncoder)
    'situation_encoded',      # Situation familiale
    'enfants',                # Nombre d'enfants
    
    # Données calculées
    'score_age_risk',         # Interaction âge-risque
    'ratio_anciennete',       # Ancienneté normalisée
]
```

### 10.3 Cible (Target)

```python
# Classification binaire ou multi-classes

# Binaire
niveau_risque = 'Faible' | 'Élevé'

# Multi-classes
niveau_risque = {
    0: 'Faible',      # score < 50
    1: 'Modéré',     # 50 <= score < 70
    2: 'Élevé',      # 70 <= score < 85
    3: 'Critique'    # score >= 85
}
```

### 10.4 Pipeline d'Entraînement

```python
# src/models/train.py

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import classification_report, roc_auc_score
import xgboost as xgb
import mlflow

def train_xgboost_model(X, y, params=None):
    """Entraîne un modèle XGBoost avec tracking MLflow"""
    
    # Setup MLflow
    mlflow.set_experiment("BOA_RPS_XGBoost")
    
    with mlflow.start_run():
        # Split données
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Log paramètres
        mlflow.log_params(params)
        
        # Entraînement
        model = xgb.XGBClassifier(**params)
        model.fit(X_train, y_train)
        
        # Prédictions
        y_pred = model.predict(X_test)
        y_proba = model.predict_proba(X_test)
        
        # Métriques
        auc = roc_auc_score(y_test, y_proba, multi_class='ovr')
        mlflow.log_metric("auc_roc", auc)
        
        # Enregistrement modèle
        mlflow.sklearn.log_model(model, "model")
        
        return model, auc
```

### 10.5 Tracking MLflow

```
MLflow Tracking Server
┌─────────────────────────────────────────────────────────────┐
│ Experiment: BOA_RPS_XGBoost                                 │
├─────────────────────────────────────────────────────────────┤
│ Run ID        │ Date       │ AUC    │ F1     │ Params      │
├───────────────┼────────────┼────────┼────────┼─────────────┤
│ run_001       │ 2024-01-01 │ 0.9234 │ 0.8912 │ max_depth=6 │
│ run_002       │ 2024-02-01 │ 0.9341 │ 0.9056 │ max_depth=8 │ ← Best
│ run_003       │ 2024-03-01 │ 0.9298 │ 0.8923 │ max_depth=5 │
└───────────────┴────────────┴────────┴────────┴─────────────┘
```

### 10.6 Hyperparamètres XGBoost

```python
params = {
    'objective': 'multi:softprob',
    'num_class': 4,
    'max_depth': 6,
    'learning_rate': 0.1,
    'n_estimators': 100,
    'subsample': 0.8,
    'colsample_bytree': 0.8,
    'random_state': 42,
    'eval_metric': 'mlogloss'
}
```

---

## 11. BASE DE DONNÉES

### 11.1 Schéma Conceptuel

```
┌─────────────────┐       ┌─────────────────┐       ┌─────────────────┐
│    EMPLOYE      │       │    FEATURE      │       │    PREDICTION   │
├─────────────────┤       ├─────────────────┤       ├─────────────────┤
│ PK matricule    │──┐    │ PK id           │──┐    │ PK id           │
│    nom          │  │    │ FK employe_id   │  │    │ FK employe_id   │
│    prenom       │  │    │ date_calcul     │  │    │ date_predict    │
│    genre        │  │    │ anciennete      │  │    │ niveau_risque   │
│    age          │  │    │ age             │  │    │ score_proba     │
│    situation    │  │    │ features_...    │  │    │ model_used      │
│    enfants      │  └───▶│ ...             │  └───▶│ ...             │
│    etudes       │       └─────────────────┘       └─────────────────┘
│    poste        │       
│    pole         │       ┌─────────────────┐
│    direction    │       │   MODEL_RUN     │
│    departement  │       ├─────────────────┤
│    ...          │       │ PK id            │
└─────────────────┘       │ date_run         │
                            │ model_name       │
                            │ auc_roc          │
                            │ f1_score         │
                            │ status           │
                            └─────────────────┘
```

### 11.2 Table EMPLOYE

```sql
CREATE TABLE employe (
    matricule VARCHAR(20) PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    prenom VARCHAR(100) NOT NULL,
    genre CHAR(1),                    -- M/F
    date_naissance DATE,
    situation VARCHAR(50),            -- Célibataire, Marié(e), etc.
    enfants INTEGER,
    etudes VARCHAR(100),
    pays VARCHAR(50),
    pole VARCHAR(50),
    region VARCHAR(50),
    direction VARCHAR(100),
    departement VARCHAR(100),
    service VARCHAR(100),
    poste VARCHAR(100),
    date_embauche DATE,
    hier_reseau_siege VARCHAR(20),    -- 'Siège' ou 'Réseau'
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### 11.3 Table FEATURE

```sql
CREATE TABLE feature (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employe_id VARCHAR(20) REFERENCES employe(matricule),
    date_calcul DATE NOT NULL,
    anciennete_jours INTEGER,
    age INTEGER,
    score_psy FLOAT,                 -- Score psychosocial actuel
    cause_risque VARCHAR(200),
    niveau_risque VARCHAR(20),
    -- Features calculées
    anciennete_norm FLOAT,
    age_risk_score FLOAT,
    familial_factor FLOAT,
    -- Métadonnées
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 11.4 Table MODEL_RUN

```sql
CREATE TABLE model_run (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    model_name VARCHAR(50),          -- 'xgboost_v1.2', 'randomforest_v1.1'
    experiment_name VARCHAR(100),
    run_id VARCHAR(50),              -- ID MLflow
    metrics_auc FLOAT,
    metrics_f1 FLOAT,
    metrics_accuracy FLOAT,
    hyperparameters TEXT,            -- JSON
    status VARCHAR(20),              -- 'success', 'failed'
    error_message TEXT
);
```

### 11.5 Connexion Python

```python
# dashboard/db_connector.py
import sqlite3
import pandas as pd

DB_PATH = "../data/rps_boa.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def fetch_overview_data():
    """Récupère les données pour le dashboard overview"""
    conn = get_connection()
    query = """
        SELECT 
            e.matricule,
            e.nom,
            e.prenom,
            e.poste,
            e.pole,
            e.direction,
            e.departement,
            e.hier_reseau_siege,
            f.score_psy,
            f.niveau_risque,
            f.cause_risque
        FROM employe e
        JOIN feature f ON e.matricule = f.employe_id
        WHERE f.date_calcul = (
            SELECT MAX(date_calcul) FROM feature
        )
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df
```

---

## 12. SÉCURITÉ ET PERMISSIONS

### 12.1 Matrice des Permissions

| Page/Fonctionnalité | Admin | RH Manager |
|---------------------|-------|------------|
| Vue Overview | ✅ Lecture | ✅ Lecture |
| Gestion Employés | ❌ | ✅ CRUD |
| Analyse Hiérarchique | ❌ | ✅ Lecture |
| Export PDF/CSV | ❌ | ✅ Export |
| Suivi Pipeline | ✅ Lecture | ❌ |
| Performance Modèles | ✅ Lecture | ❌ |
| Configuration Admin | ✅ CRUD | ❌ |
| Assistant IA | ✅ | ✅ |

### 12.2 Implémentation

```python
# Protection au niveau des pages
def require_role(allowed_roles):
    if st.session_state.get('role') not in allowed_roles:
        st.error("⛔ Accès non autorisé")
        st.info("Cette section est réservée aux utilisateurs autorisés.")
        st.stop()

# Dans chaque page protégée
@require_role(['admin'])
def admin_page():
    st.title("Administration")
    # Contenu admin
```

### 12.3 Bonnes Pratiques de Sécurité

| Aspect | Actuel | Recommandé |
|--------|--------|------------|
| Mots de passe | Texte brut (démo) | bcrypt + salt |
| HTTPS | Non | Obligatoire |
| Sessions | Streamlit state | JWT avec expiration |
| Audit | Non | Logs dans table SQL |
| Rate limiting | Non | Fail2ban / API Gateway |
| Injection SQL | Paramétrisé | Déjà fait ✅ |

---

## 13. DÉPLOIEMENT

### 13.1 Option 1: Local

```bash
# 1. Activer venv
.venv\Scripts\activate

# 2. Installer dépendances
pip install streamlit plotly pandas numpy xgboost scikit-learn mlflow

# 3. Lancer dashboard
cd dashboard
streamlit run app.py --server.port 8501

# 4. Lancer MLflow (optionnel)
mlflow ui --port 5000
```

### 13.2 Option 2: Docker

```dockerfile
# dashboard/Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address", "0.0.0.0"]
```

```yaml
# docker-compose.yml
version: '3.8'
services:
  dashboard:
    build: ./dashboard
    ports:
      - "8501:8501"
    environment:
      - DB_HOST=db
      - DB_PORT=5432
    volumes:
      - ./data:/data
    depends_on:
      - db

  db:
    image: postgres:15
    environment:
      POSTGRES_DB: rps_boa
      POSTGRES_USER: boa
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - pgdata:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  mlflow:
    image: ghcr.io/mlflow/mlflow:latest
    command: mlflow ui --backend-uri postgresql://boa:${DB_PASSWORD}@db:5432/rps_boa
    ports:
      - "5000:5000"
    depends_on:
      - db

volumes:
  pgdata:
```

### 13.3 Option 3: Cloud (Futur)

| Provider | Services |
|----------|----------|
| **Azure** | Azure App Service + Azure ML + Azure SQL |
| **AWS** | ECS/Fargate + SageMaker + RDS |
| **GCP** | Cloud Run + Vertex AI + Cloud SQL |

---

## 14. TESTS ET VALIDATION

### 14.1 Structure des Tests

```
tests/
├── __init__.py
├── test_models.py           # Tests des modèles ML
│   ├── test_model_training()
│   ├── test_model_prediction()
│   └── test_model_metrics()
│
└── test_preprocessing.py   # Tests du preprocessing
    ├── test_feature_extraction()
    ├── test_data_cleaning()
    └── test_encoding()
```

### 14.2 Exemples de Tests

```python
# tests/test_models.py
import pytest
from src.models.train import train_xgboost_model
from sklearn.datasets import make_classification

def test_model_training():
    """Test que le modèle s'entraîne sans erreur"""
    # Générer données fictives
    X, y = make_classification(n_samples=100, n_features=10, n_classes=4)
    
    # Entraîner
    model, auc = train_xgboost_model(X, y)
    
    # Assertions
    assert model is not None
    assert 0 <= auc <= 1

def test_model_prediction():
    """Test que les prédictions sont cohérentes"""
    # ...
    assert len(y_pred) == len(X_test)
    assert set(y_pred).issubset({0, 1, 2, 3})
```

### 14.3 Exécution

```bash
# Tous les tests
pytest tests/ -v

# Couverture
pytest tests/ --cov=src --cov-report=html

# Tests spécifiques
pytest tests/test_models.py::test_model_prediction -v
```

---

## 15. MÉTRIQUES ET KPIs

### 15.1 KPIs Dashboard

| KPI | Description | Calcul |
|-----|-------------|--------|
| **Effectif Total** | Nombre total d'employés suivis | COUNT(*) |
| **Employés à Risque** | Nombre avec niveau "Élevé" ou "Critique" | COUNT WHERE niveau_risque IN ('Élevé', 'Critique') |
| **Score Moyen PSY** | Moyenne des scores psychosociaux | AVG(score_psy) |
| **% Risque** | Proportion d'employés à risque | (à risque / total) * 100 |

### 15.2 Niveaux de Risque

```
Score PSY (0-100)
├───────────────────────────────
│  Critique  │  85-100  │ 🔴
│  Élevé     │  70-84   │ 🟠
│  Modéré    │  50-69   │ 🟡
│  Faible    │   0-49   │ 🟢
```

### 15.3 Métriques Modèle

| Métrique | Cible | Acceptable |
|----------|-------|------------|
| AUC-ROC | > 0.95 | > 0.90 |
| F1-Score | > 0.90 | > 0.85 |
| Accuracy | > 0.92 | > 0.88 |
| Precision | > 0.88 | > 0.82 |
| Recall | > 0.88 | > 0.82 |

---

## 📝 NOTES POUR LA PRÉSENTATION PPT

### Structure Recommandée

1. **Slide Titre** - BOA RPS - Système Intelligent de Gestion des Risques Psychosociaux
2. **Slide Problématique** - Contexte et enjeux BOA
3. **Slide Architecture** - Vue d'ensemble du système
4. **Slide Stack** - Technologies utilisées
5. **Slide Dashboard** - Fonctionnalités principales
6. **Slide Auth** - Système d'authentification
7. **Slide i18n** - Support multilingue
8. **Slide Design** - Choix UI/UX
9. **Slide Assistant** - Chatbot IA
10. **Slide Pipeline** - Airflow DAG
11. **Slide ML** - Modèles de prédiction
12. **Slide Sécurité** - Permissions et rôles
13. **Slide Déploiement** - Options de déploiement
14. **Slide Conclusion** - Résumé et roadmap

### Points Clés à Mentionner

- ✅ Architecture modulaire et extensible
- ✅ Confidentialité des données RH
- ✅ Interface moderne et accessible
- ✅ Automatisation complète (Airflow)
- ✅ Précision des modèles ML (>90%)
- ✅ Support 3 langues (FR/EN/AR)
- ✅ Déploiement Docker

---

*Document généré pour support de présentation PowerPoint*
*Version: 1.0 | Date: 2024*
