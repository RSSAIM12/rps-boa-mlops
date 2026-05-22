# 🚀 BOA RPS Dashboard - Guide de Démarrage Rapide

## ⚡ Démarrage en 5 minutes

### 1️⃣ Prérequis

```bash
# Python 3.8+
python --version

# Dépendances installées
pip install -r requirements.txt
```

### 2️⃣ Lancer l'Application

```bash
cd dashboard
streamlit run app.py
```

**✅ L'interface s'ouvre automatiquement à** http://localhost:8501

---

## 🔑 Se Connecter

### Compte HR Manager (Recommandé)
```
📧 Utilisateur: rh
🔐 Mot de passe: rh123
```

**Accès à**:
- 📊 Tableau de bord
- 🏢 Analyse hiérarchique
- 👥 Gestion employés
- 🤖 Assistant intelligent

### Compte Admin
```
📧 Utilisateur: admin
🔐 Mot de passe: admin123
```

**Accès à**:
- 🔄 Suivi pipeline
- 📈 Performance modèles
- ⚙️ Configuration système

---

## 🎯 Fonctionnalités Principales

### 📊 Tableau de Bord
1. Cliquez sur **"📊 Tableau de Bord"** dans le menu
2. Consultez les **4 KPIs** principaux
3. Analysez les **graphiques** du risque
4. Téléchargez les données

### 🏢 Analyse Hiérarchique
1. Cliquez sur **"🏢 Analyse Hiérarchique"**
2. Explorez le **graphique Sunburst** (interactif)
3. Sélectionnez une **région/pôle** pour voir l'évolution
4. Consultez le tableau détaillé

### 👥 Gestion Employés
1. Cliquez sur **"👥 Liste des Employés"**
2. Utilisez les **filtres** (nom, risque, pôle)
3. Cliquez sur un employé pour voir les **détails complets**
4. **Exportez** les données (PDF, CSV, Excel)

### 🤖 Assistant Intelligent
1. Cliquez sur **"🤖 Assistant Intelligent"**
2. Posez des **questions naturelles** (FR/EN/AR)
3. Utilisez les **questions rapides** suggérées
4. Consultez l'**historique conversationnel**

---

## 🌐 Langue & Thème

### Changer la Langue

1. Ouvrez la **sidebar** (menu gauche)
2. Sélectionnez dans le sélecteur **"Langue"**
   - 🇫🇷 Français
   - 🇬🇧 English
   - 🇸🇦 العربية

### Activer le Mode Clair

1. Ouvrez la **sidebar**
2. Cliquez sur le **toggle "Mode Sombre"**
   - 🌙 Désactivé = Mode Clair
   - ☀️ Activé = Mode Sombre

---

## 💾 Exporter les Données

### Depuis le Tableau de Bord
- Aucun export direct (données affichées)

### Depuis l'Analyse Hiérarchique
- **CSV**: Bouton "Télécharger les données"

### Depuis la Gestion Employés
- **PDF**: Rapport formaté avec logo BOA
- **CSV**: Fichier Excel-compatible
- **Excel**: Fichier .xlsx direct

---

## 🎨 Interface Visuellement

### Couleurs

- 🔵 **Bleu BOA**: Boutons et titres principaux
- 🟡 **Or BOA**: Accents et mises en avant
- 🟢 **Vert**: Risque faible
- 🟡 **Orange**: Risque modéré
- 🔴 **Rouge**: Risque élevé/critique

### Icônes Utilisés

- 📊 Dashboard
- 🏢 Hiérarchie
- 👥 Employés
- 🤖 Assistant
- 📥 Télécharger
- 🔍 Rechercher
- ⚙️ Paramètres
- 🚪 Déconnexion

---

## ❓ Questions Fréquentes

### Q: Pourquoi les données sont vides?
**R**: Le pipeline Airflow doit avoir été exécuté au moins une fois. Vérifiez que la base de données contient des données de prédiction.

### Q: Puis-je modifier mes données?
**R**: Non, c'est une interface **lecture seule**. Les modifications se font via le pipeline Airflow ou directement en base.

### Q: Comment exporter tous les employés?
**R**: Ôtez tous les filtres (sélectionnez tous les risques, "Tous" pour région) puis cliquez export.

### Q: L'assistant comprend-il le français?
**R**: Oui! L'assistant fonctionne en FR/EN/AR avec **réponses localisées**.

### Q: Puis-je utiliser ceci sur téléphone?
**R**: L'interface est responsive mais optimisée pour **desktop/tablette**.

---

## 🔐 Sécurité & Confidentialité

✅ **Accès sécurisé** par authentification  
✅ **Rôles distincts** (Admin vs RH Manager)  
✅ **Données confidentielles** protégées  
✅ **SSL/HTTPS** en production  

⚠️ **Ne partagez PAS vos identifiants!**

---

## 📞 Support

Besoin d'aide?
- **Email**: rps@bank-of-africa.com
- **Slack**: #rps-support
- **Documentation**: Voir DASHBOARD_IMPLEMENTATION_GUIDE.md

---

## 🎓 Conseils d'Utilisation

1. **Commencez par le Tableau de Bord** pour avoir une vue d'ensemble
2. **Explorez le Sunburst** pour comprendre la hiérarchie
3. **Utilisez les filtres** pour isoler les cas particuliers
4. **Consultez l'Assistant** pour des questions spécifiques
5. **Exportez régulièrement** les données pour traçabilité

---

**Bienvenue dans le Système RPS BOA! 🎉**

Dernière mise à jour: 28 avril 2026
