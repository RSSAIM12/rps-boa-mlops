# 🏦 BOA RPS Dashboard - Guide d'Implémentation Complet

## 📋 Vue d'ensemble du Projet

Le Système Intelligent RPS (Risque Psychosocial) de Bank of Africa est une application Streamlit professionnelle, moderne et sécurisée destinée à la gestion et à l'analyse du risque d'attrition des employés.

### 🎯 Objectifs Réalisés

✅ **Interface Professionnelle & Design Premium**
- Design moderne inspiré de l'identité visuelle Bank of Africa
- Palette de couleurs officielle BOA (Bleu #0033a0, Or #c6a350)
- Effectes glassmorphism sophistiqués avec backdrop filters
- Animations fluides et transitions élégantes

✅ **Système de Gestion des Utilisateurs**
- Authentification sécurisée avec rôles distincts
- Admin: Accès complet au pipeline et MLOps
- RH Manager: Accès aux dashboards et analyses d'employés
- Gestion des permissions par rôle

✅ **Mode Sombre/Clair Complet**
- Basculement en temps réel
- Persistance du choix dans la session
- Palettes de couleurs optimisées pour chaque mode
- Support CSS dynamique

✅ **Support Multilingue (i18n)**
- Français (FR) - défaut
- Anglais (EN)
- Arabe (AR)
- Traductions complètes de l'interface
- Sélection de langue persistante dans la session

✅ **Assistant Intelligent 🤖**
- Bouton flottant animé en bas à droite
- Chatbot interactif avec mémoire conversationnelle
- Réponses intelligentes basées sur les données du tableau de bord
- Support multilingue complet
- Questions rapides suggérées

✅ **Dashboards RH Enrichis**
- Tableau de bord Vue d'ensemble avec KPIs
- Analyse hiérarchique interactive (Sunburst)
- Distribution des risques par niveau
- Évolution temporelle des risques
- Graphiques Plotly interactifs et responsifs

✅ **Gestion des Employés**
- Liste complète avec filtres avancés
- Recherche par nom, prénom, matricule
- Filtrage par niveau de risque
- Filtrage par région/pôle
- Vue détaillée avec infos professionnelles et personnelles
- Export multiformat (PDF, CSV, Excel)

✅ **Navigation Intuitivo**
- Menu principal dynamique par rôle
- Sélection persistante de page
- Header avec titre et badge BOA
- Sidebar avec branding et options utilisateur

---

## 🏗️ Architecture et Structure

### Hiérarchie des Répertoires

```
dashboard/
├── app.py                    # Application principale
├── auth.py                   # Système d'authentification
├── i18n.py                   # Support multilingue
├── assets/
│   └── style.css             # Feuille de style personnalisée
└── pages/
    ├── overview.py           # Tableau de bord général
    ├── hierarchy.py          # Analyse hiérarchique
    ├── employees.py          # Gestion employés
    ├── assistant.py          # Assistant intelligent
    ├── pipeline_status.py    # Suivi pipeline (Admin)
    ├── model_tracking.py     # Performance modèles (Admin)
    └── admin_config.py       # Configuration système (Admin)
```

---

## 🎨 Design & Thème Visuel

### Couleurs BOA

```css
--boa-primary: #0033a0       /* Bleu principal */
--boa-primary-light: #1a4fce /* Bleu clair */
--boa-primary-dark: #001b5c  /* Bleu foncé */
--boa-accent: #c6a350        /* Or/Accent */
--boa-accent-light: #e0c278  /* Or clair */
--boa-accent-dark: #8b7434   /* Or foncé */
```

### Typographie

- **Font**: Inter (sans-serif)
- **Weights**: 100, 300, 400, 500, 600, 700, 800
- **H1**: 2.25rem, 700 weight
- **H2**: 1.875rem, 700 weight (Couleur: or accent)
- **H3**: 1.5rem, 700 weight
- **Body**: 14px, 400 weight
- **Small**: 12px, 400 weight

### Composants UI

#### Bouton Flottant Assistant
- Position: Fixed, bottom-right
- Bande: Gradient Or BOA
- Animation: Pulse continue + Hover scale
- Interaction: Au clic, ouvre le chatbot

#### Cartes (Cards)
- Background: Glassmorphic (transparent + blur)
- Border: 1px, low opacity
- Border-radius: 16px
- Shadow: 0 8px 32px rgba(0,0,0,0.1)

#### Badges
- Risk Level Coloring:
  - **Critique**: Red gradient
  - **Élevé**: Orange gradient
  - **Modéré**: Blue gradient
  - **Faible**: Green gradient

---

## 🔐 Authentification & Rôles

### Identifiants de Démo

```
Admin:
  Utilisateur: admin
  Mot de passe: admin123
  Rôle: Administrateur Système

HR Manager:
  Utilisateur: rh
  Mot de passe: rh123
  Rôle: Responsable RH
```

### Flux d'Authentification

```
1. Utilisateur arrive sur app.py
2. Vérification: check_password()
3. Si non authentifié → Afficher login.html
4. Sélection langue
5. Entrée credentials
6. Validation role (admin/rh_manager)
7. Session state mise à jour
8. Redirection vers page appropriée
```

### Permissions par Rôle

| Action | Admin | RH Manager |
|--------|-------|-----------|
| Voir tableau de bord | ✅ Pipeline | ✅ Risques |
| Voir employés | ❌ | ✅ |
| Gérer modèles | ✅ | ❌ |
| Exporter données | ❌ | ✅ |
| Admin config | ✅ | ❌ |

---

## 🌐 Multilingue (i18n)

### Structure des Traductions

Le fichier `i18n.py` contient un dictionnaire `TRANSLATIONS`:

```python
TRANSLATIONS = {
    "fr": { "app_title": "Système Intelligent RPS", ... },
    "en": { "app_title": "Intelligent RPS System", ... },
    "ar": { "app_title": "نظام RPS الذكي", ... }
}
```

### Utilisation

```python
# Dans les pages:
get_translation('key_name')           # Retourne traduction
get_translation('key_with_args', val) # Avec paramètres formatés
```

### Langues Supportées

- 🇫🇷 **Français** (FR) - 180+ clés traduites
- 🇬🇧 **English** (EN) - 180+ clés traduites  
- 🇸🇦 **العربية** (AR) - 180+ clés traduites

---

## 📊 Pages & Fonctionnalités

### 1️⃣ Tableau de Bord (overview.py)

**Accès**: RH Manager uniquement

**Composants**:
- 4 KPIs: Total employés, haut risque, score moyen, alertes
- Graphique pie 🥧: Distribution des risques
- Graphique barres: Top 10 départements à risque
- Graphique ligne: Évolution temporelle
- Tableau récapitulatif par entité

**Filtres**: Aucun (affichage global)

### 2️⃣ Analyse Hiérarchique (hierarchy.py)

**Accès**: RH Manager uniquement

**Composants**:
- KPIs Siège vs Réseau
- Graphique Sunburst interactif (cliquable)
- Évolution par entité sélectionnée
- Tableau détaillé par niveau hiérarchique
- Export CSV

**Hiérarchie analysée**:
```
Siège/Réseau → Pôle → Direction → Département → Division → Service
```

### 3️⃣ Gestion Employés (employees.py)

**Accès**: RH Manager uniquement

**Fonctionnalités**:
- Recherche: Nom, prénom, matricule
- Filtres: Niveau risque, région/pôle
- Tableau avec tri par score
- Fiche détaillée par employé (prof + perso + risque)
- Exports: PDF, CSV, Excel

**Infos Affichées**:
- Prof: Poste, structure, pôle, département
- Perso: Genre, situation, enfants, études
- Risque: Score PSY, cause identifiée

### 4️⃣ Assistant IA (assistant.py)

**Accès**: RH Manager uniquement

**Capacités**:
- Chat conversationnel avec mémoire
- Analyse contexte données
- Réponses intelligentes:
  - "Combien d'employés?" → Compte total
  - "Employés à risque?" → Distribution
  - "Département?" → Top department
  - "Score?" → Moyenne + analyse
- Questions rapides suggérées
- Support multilingue complet

---

## 🌓 Mode Clair/Sombre

### CSS Variables - Dark Mode (Défaut)

```css
--bg-main: #0f172a;           /* Fond principal */
--bg-card: rgba(30, 41, 59, 0.7); /* Fond cartes */
--bg-sidebar: #0a0f1d;        /* Fond sidebar */
--text-main: #f8fafc;         /* Texte principal */
--text-muted: #94a3b8;        /* Texte secondaire */
--border: rgba(255, 255, 255, 0.1);
```

### CSS Variables - Light Mode

```css
--bg-main: #f8f9fa;
--bg-card: #ffffff;
--bg-sidebar: #f3f5f7;
--text-main: #1a202c;
--text-muted: #718096;
--border: rgba(0, 51, 160, 0.1);
```

### Activation

Stockée dans `st.session_state.dark_mode`:
- `True` → Dark mode
- `False` → Light mode
- Persistante dans la session utilisateur

---

## 📦 Dépendances

```
streamlit==1.38.0              # Framework web
plotly==5.24.1                 # Graphiques interactifs
pandas==2.2.2                  # Manipulation données
openpyxl==3.1.5                # Export Excel
psycopg2-binary==2.9.9         # PostgreSQL client
fpdf2==2.8.1                   # Génération PDF
```

---

## 🚀 Déploiement & Exécution

### Lancement Local

```bash
cd dashboard
streamlit run app.py
```

**URL**: http://localhost:8501

### Configuration Production

```bash
streamlit run app.py \
  --server.port 8501 \
  --server.address 0.0.0.0 \
  --theme.base dark
```

### Variables d'Environnement

```bash
DATABASE_URL=postgresql://user:pass@localhost/rps_boa
STREAMLIT_SERVER_HEADLESS=true
```

---

## 🔧 Configuration & Personnalisation

### Modifier Couleurs

Éditer `assets/style.css` - section `:root`:

```css
:root {
    --boa-primary: #0033a0;    /* Change le bleu */
    --boa-accent: #c6a350;     /* Change l'or */
}
```

### Ajouter Langue

1. Éditer `i18n.py`
2. Ajouter entrée dans `TRANSLATIONS`:

```python
"de": {
    "app_title": "Intelligentes RPS-System",
    ...
}
```

3. Ajouter option dans `app.py` sidebar

### Modifier Authentification

`auth.py` - Fonction `check_password()`:

```python
if user == "custom_user" and password == "custom_pass":
    st.session_state.authenticated = True
    st.session_state.role = "custom_role"
```

---

## 📈 Améliorations Futures

1. **Intégration API**: Connexion backend via FastAPI
2. **Real-time Alerts**: Notifications WebSocket
3. **Export Avancé**: Rapport Word/PowerPoint auto-généré
4. **Analytics**: Tracking utilisateur et usage
5. **Permission Management**: RBAC avancé
6. **Mobile Support**: Responsive design complet
7. **Data Versioning**: Historique des versions données
8. **Integration MLflow**: Suivi modèles direct

---

## 🐛 Dépannage

### Erreur: "Database error"

```
Cause: Connexion PostgreSQL impossible
Solution: Vérifier DATABASE_URL et logs Airflow
```

### Erreur: "Page not found"

```
Cause: Fichier page manquant ou chemin incorrect
Solution: Vérifier existence du fichier dans pages/
```

### Graphiques vides

```
Cause: Données non disponibles (pipeline non exécuté)
Solution: Exécuter DAG Airflow une fois minimum
```

---

## 📞 Support & Contact

**Équipe Développement**: RPS BOA Team
**Email**: rps@bank-of-africa.com
**Documentation**: Voir README.md

---

## 📄 Historique des Versions

### v1.0.0 (28/04/2026) ✅
- ✅ Interface design premium
- ✅ Support multilingue (FR/EN/AR)
- ✅ Mode clair/sombre
- ✅ Assistant IA chatbot
- ✅ Dashboards enrichis
- ✅ Gestion employés avancée
- ✅ Exports multiformat
- ✅ Navigation intelligente

---

## 📜 Licence & Droits

Propriété de Bank of Africa  
Utilisation réservée au personnel autorisé  
Confidentialité renforcée

---

**Dernier mise à jour**: 28 avril 2026  
**Status**: Production-Ready ✅
