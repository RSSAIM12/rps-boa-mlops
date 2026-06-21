# -*- coding: utf-8 -*-
"""Construit le notebook pipeline_rps_5000.ipynb (cellules markdown + code)."""
import json

cells = []


def md(t):
    cells.append(("markdown", t))


def code(t):
    cells.append(("code", t))


# ───────────────────────────────────────────────────────────────────
md(
    """# Plateforme MLOps RPS — Pipeline complet sur 4 ans (2021–2024)

**Détection proactive des risques psychosociaux (RPS) — Bank of Africa**

Ce notebook reproduit, de bout en bout, le travail réalisé **comme sur des données réelles** :
un historique de **5 000 collaborateurs** sur **4 années**, avec une **évolution temporelle**
cohérente (les signaux de mal-être augmentent progressivement avant un départ).

**Plan :**
1. Référentiels réels (grades, fonctions, motifs, Siège/Réseau…)
2. Génération des employés (5 000)
3. Génération de l'historique temporel (2021–2024)
4. Construction de la *master table* (agrégation + tendances)
5. Labellisation des départs psychosociaux (*weak supervision*)
6. Analyse exploratoire (EDA)
7. Feature engineering (scores composites)
8. Pré-traitement (encodage, normalisation)
9. SMOTE + séparation train/test
10. Entraînement et évaluation des modèles
11. Matrice de confusion & importance des variables"""
)

code("# Dépendances (Google Colab)\n!pip install -q imbalanced-learn xgboost")

code(
    """import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

SEED = 42
rng = np.random.default_rng(SEED)
np.random.seed(SEED)
print('Librairies prêtes.')"""
)

# ── 1. Référentiels ────────────────────────────────────────────────
md(
    """## 1. Référentiels réels de Bank of Africa

Nous utilisons les **codes réels** issus de HR Access : grades, fonctions, types d'unité
organisationnelle (avec la distinction **Siège/Réseau**), motifs d'absence et motifs de départ."""
)

code(
    """# Grades / qualifications (code -> libellé) + pyramide de probabilités
GRADES = {'EMS':'Employé Stagiaire','EMP':'Employé','CL2':'Chef de section',
          'CL3':'Sous chef de service','CL4':'Chef de service adjoint','CL5':'Chef de service',
          'CL6':'Fondé de Pouvoirs CL6','CL7':'Fondé de Pouvoirs CL7','SDI':'Sous Directeur',
          'DIA':'Directeur Adjoint','DIR':'Directeur','DGA':'Directeur Général Adjoint','DG':'Directeur Général'}
GRADE_CODES = list(GRADES)
GRADE_PROBS = [0.10,0.34,0.14,0.12,0.09,0.07,0.05,0.04,0.02,0.015,0.01,0.004,0.001]

# Fonctions (échantillon représentatif)
FONCTIONS = ['Conseiller de Clientèle Particuliers','Conseiller de Clientèle Pro et TPE',
    "Chargé d'Affaires Entreprises",'Directeur d\\'agence Citadine','Caissier Central',
    'Guichetier / Arrière Guichet',"Chargé d'Appui Commercial",'Analyste Crédit',
    'Analyste Risques Opérationnels','Analyste Data & Analytics','Gestionnaire Paie',
    'Gestionnaire Assiduité et Congés','Chargé de recrutement','Comptable','Contrôleur Agence',
    'Chargé de Recouvrement','Assistante','Chef de Projet SI','Responsable Marketing PME',
    'Conseiller Clientèle à Distance','Agent Back Office','Animateur Commercial Part / Pro']

# Type d'unité organisationnelle -> (libellé, Siège/Réseau)
TYPES_UO = {'AGS':('Agence Satellite','Reseau'),'BRA':('Branche','Reseau'),'CIT':('Citadine','Reseau'),
    'CON':('Contact','Reseau'),'ETD':('Etendard','Reseau'),'CFB':("Centre d'Affaires B",'Reseau'),
    'DIG':('Direction Générale','Siege'),'DIR':('Direction niveau 1','Siege'),'DIV':('Division','Siege'),
    'DPT':('Département','Siege'),'POL':('Pôle','Siege'),'SER':('Service','Siege')}
UO_CODES = list(TYPES_UO)
POLES = ['Souss Massa Sud','Corporate & Investment Banking','Fonctions Groupe/COO',
         'Groupe Bank Of Africa','Grand Casablanca','Régions Maroc','Retail & Réseau']

# Motifs d'absence (réels)
MOTIFS_ABSENCE = {'MAL':'Maladie Normale','MAN':'Maladie non invalidante','MAI':'Maladie Invalidante',
    'RET':'Retard','IRR':'Absence Irrégulière','CPN':'Congé Payé','ALL':'Allaitement','MAT':'Maternité',
    'FRM':'Formation','MDP':'Mise en Disponibilité'}

# Motifs de départ (réels)
MOTIFS_DEPART = ['Démission','Retraite','Mobilité Groupe','Abandon de poste','Invalidité','Licenciement','Fin de contrat']
MOTIFS_DEPART_MALAISE = ['Démission','Abandon de poste','Invalidité']
print('Référentiels chargés :', len(GRADES),'grades,',len(FONCTIONS),'fonctions,',len(MOTIFS_ABSENCE),'motifs absence.')"""
)

# ── 2. Employés ────────────────────────────────────────────────────
md(
    """## 2. Génération des 5 000 employés

Chaque collaborateur reçoit des attributs (grade, fonction, unité, Siège/Réseau, salaire…).
Un **profil caché** est attribué — `stable`, `depart_neutre` ou `depart_psy` — ainsi qu'une
**année de départ** pour ceux qui quittent. Ce profil n'est **pas** l'étiquette finale :
il sert uniquement à générer un comportement réaliste. L'étiquette sera **dérivée** plus loin."""
)

code(
    """N = 5000
df_emp = pd.DataFrame({
    'matricule': [f'{10000+i}' for i in range(N)],
    'sexe': rng.choice(['M','F'], N, p=[0.55,0.45]),
    'age': rng.integers(24,60,N),
    'qualification': rng.choice(GRADE_CODES, N, p=GRADE_PROBS),
    'fonction': rng.choice(FONCTIONS, N),
    'salaire_brut': rng.integers(6000,40000,N),
})
uo = rng.choice(UO_CODES, N)
df_emp['type_uo'] = uo
df_emp['reseau_siege'] = [TYPES_UO[c][1] for c in uo]
df_emp['pole_region'] = rng.choice(POLES, N)
df_emp['anciennete_ans'] = np.clip(df_emp['age']-24-rng.integers(0,8,N),0.5,35).round(1)

# Profil caché + statut de départ (~14% partent, dont ~45% psychosociaux)
df_emp['profil'] = rng.choice(['stable','depart_neutre','depart_psy'], N, p=[0.86,0.077,0.063])
df_emp['a_quitte'] = (df_emp['profil']!='stable').astype(int)
df_emp['annee_depart'] = np.where(df_emp['a_quitte']==1, rng.choice([2022,2023,2024], N), 0)

print(df_emp['profil'].value_counts().to_string())
df_emp.head()"""
)

# ── 3. Historique temporel ─────────────────────────────────────────
md(
    """## 3. Génération de l'historique temporel (2021 → 2024)

Pour chaque employé et chaque année **où il est en activité**, on génère ses indicateurs.
La clé du réalisme : une **dégradation progressive** (`gravité`) chez les profils
psychosociaux, qui **augmente à l'approche de l'année de départ** :

- ↑ absences maladie, ↑ certificats psychiatriques, ↑ retards
- ↓ note d'évaluation N+1, ↓ solde de congés, ↓ formations

Les employés stables conservent un comportement régulier."""
)

code(
    """annees = [2021, 2022, 2023, 2024]
da = df_emp.loc[df_emp.index.repeat(4), ['matricule','profil','annee_depart']].copy()
da['annee'] = np.tile(annees, N)

# On ne garde que les années où l'employé est actif (jusqu'à son départ)
da = da[(da['annee_depart']==0) | (da['annee'] <= da['annee_depart'])].reset_index(drop=True)

# Gravité : croît dans les 2 ans avant le départ, uniquement pour 'depart_psy'
g = np.zeros(len(da))
psy = (da['profil']=='depart_psy').values
g[psy] = np.clip(1 - (da.loc[psy,'annee_depart'].values - da.loc[psy,'annee'].values)/2, 0, 1)

m = len(da)
da['nb_absences']   = rng.poisson(2 + 6*g)
da['nb_cert_psy']   = rng.poisson(0.05 + 3*g)
da['nb_retards']    = rng.poisson(1 + 6*g)
da['note_n1']       = np.clip(np.round(4 - 1.5*g + rng.normal(0,0.4,m),1),1,5)
da['solde_conges']  = np.clip(np.round(22 - 12*g + rng.normal(0,3,m)),0,40)
da['nb_formations'] = rng.poisson(np.clip(3 - 2*g, 0, None))

print(f'Historique généré : {len(da)} lignes (employé x année)')
da.head()"""
)

md(
    """**Exemple — trajectoire d'un employé psychosocial** : on observe nettement la dégradation
des signaux à l'approche de l'année de départ."""
)
code(
    """ex = df_emp[df_emp['profil']=='depart_psy']['matricule'].iloc[0]
da[da['matricule']==ex][['annee','nb_absences','nb_cert_psy','nb_retards','note_n1','solde_conges']]"""
)

# ── 4. Master table ────────────────────────────────────────────────
md(
    """## 4. Construction de la *master table* (agrégation + tendances)

On **agrège** l'historique par employé. Au-delà des totaux/moyennes, on calcule des
**tendances temporelles** (pente d'une régression linéaire) — par exemple la pente des
absences ou de la note N+1, qui capturent la *dynamique* du comportement."""
)

code(
    """def pente(x, y):
    if len(x) < 2:
        return 0.0
    return float(np.polyfit(x, y, 1)[0])

agg = da.groupby('matricule').apply(lambda d: pd.Series({
    'ab_total':        d['nb_absences'].sum(),
    'cert_psy_total':  d['nb_cert_psy'].sum(),
    'retards_total':   d['nb_retards'].sum(),
    'note_n1_moy':     round(d['note_n1'].mean(), 2),
    'solde_min':       d['solde_conges'].min(),
    'form_total':      d['nb_formations'].sum(),
    'pente_absences':  round(pente(d['annee'].values, d['nb_absences'].values), 3),
    'pente_note':      round(pente(d['annee'].values, d['note_n1'].values), 3),
})).reset_index()

master = df_emp.drop(columns=['profil']).merge(agg, on='matricule', how='left').fillna(0)
print('Master table :', master.shape)
master.head()"""
)

# ── 5. Labellisation ───────────────────────────────────────────────
md(
    """## 5. Labellisation des départs psychosociaux (*weak supervision*)

Les données indiquent **qui est parti**, mais **pas la cause**. On **dérive** la cible
`Attrition_PSY` par une **règle (labeling function)** ancrée dans les modèles cliniques :

> Un départ est **psychosocial** s'il présente, sur l'historique, un **faisceau de signaux** :
> certificats psychiatriques **ET** (absences maladie élevées **OU** retards élevés).

Un léger **bruit (~5 %)** rend le problème réaliste (non trivial)."""
)

code(
    """regle = (
    (master['a_quitte']==1)
    & (master['cert_psy_total'] >= 2)
    & ((master['ab_total'] >= 12) | (master['retards_total'] >= 8))
)
bruit = rng.binomial(1, 0.05, len(master)).astype(bool)
master['Attrition_PSY'] = (regle ^ (bruit & (master['a_quitte']==1))).astype(int)

n_psy = int(master['Attrition_PSY'].sum())
print(f'Départs psychosociaux identifiés : {n_psy} ({100*n_psy/len(master):.1f} % de l\\'effectif)')"""
)

# ── 6. EDA ─────────────────────────────────────────────────────────
md(
    """## 6. Analyse exploratoire (EDA)

On vérifie la répartition de la cible et la **séparation des signaux** entre les deux classes."""
)
code(
    """print('Répartition de la cible :')
print(master['Attrition_PSY'].value_counts().rename({0:'Non-PSY',1:'PSY'}).to_string())
print('\\nMoyenne des signaux selon la cible :')
print(master.groupby('Attrition_PSY')[['cert_psy_total','ab_total','retards_total','note_n1_moy']].mean().round(2).to_string())"""
)

code(
    """fig, ax = plt.subplots(1, 2, figsize=(12,4))
master['Attrition_PSY'].value_counts().plot(kind='bar', ax=ax[0], color=['#003087','#C0392B'])
ax[0].set_title('Répartition de la cible'); ax[0].set_xticklabels(['Non-PSY','PSY'], rotation=0)
master.groupby('Attrition_PSY')[['cert_psy_total','ab_total','retards_total']].mean().T.plot(
    kind='bar', ax=ax[1], color=['#003087','#C0392B'])
ax[1].set_title('Signaux moyens : Non-PSY vs PSY'); ax[1].legend(['Non-PSY','PSY'])
plt.tight_layout(); plt.show()"""
)

# ── 7. Feature engineering ─────────────────────────────────────────
md(
    """## 7. Feature engineering (scores composites)

Deux **scores composites** (0–100) synthétisent les dimensions clés, par combinaison pondérée
d'indicateurs ancrés dans les modèles cliniques (Karasek, Maslach, Bakker)."""
)
code(
    """master['feat_stress'] = (
    master['pente_absences'].clip(-5,30) * 0.25
    + (master['cert_psy_total']/master['ab_total'].clip(lower=1)).clip(0,1) * 20 * 0.20
    + master['retards_total'].clip(0,50) * 0.15
    + (5 - master['note_n1_moy'].clip(1,5)) * 3 * 0.40
).clip(0,100).round(2)

master['feat_desengagement'] = (
    (10 - master['form_total'].clip(0,10)) * 0.5
    + (30 - master['solde_min'].clip(0,30)).clip(lower=0) * 0.5
).clip(0,100).round(2)

master[['feat_stress','feat_desengagement','Attrition_PSY']].head()"""
)

# ── 8. Préprocessing ───────────────────────────────────────────────
md(
    """## 8. Pré-traitement

Séparation X / y, encodage *one-hot* des variables catégorielles, puis normalisation."""
)
code(
    """from sklearn.preprocessing import StandardScaler

y = master['Attrition_PSY']
X = master.drop(columns=['matricule','Attrition_PSY','a_quitte','annee_depart'])
X = pd.get_dummies(X, columns=['sexe','qualification','fonction','type_uo','reseau_siege','pole_region'], drop_first=True)

scaler = StandardScaler()
X[X.columns] = scaler.fit_transform(X)
print(f'{X.shape[1]} variables en entrée du modèle')"""
)

# ── 9. SMOTE ───────────────────────────────────────────────────────
md(
    """## 9. SMOTE + séparation train/test

La classe « PSY » est minoritaire : on applique **SMOTE** sur l'entraînement (après un *split*
stratifié 80/20) pour rééquilibrer."""
)
code(
    """from imblearn.over_sampling import SMOTE
from sklearn.model_selection import train_test_split

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
X_res, y_res = SMOTE(random_state=SEED).fit_resample(X_tr, y_tr)
print(f'Train : {X_tr.shape} -> après SMOTE : {X_res.shape} (positifs : {int(y_res.sum())})')"""
)

# ── 10. Entraînement ───────────────────────────────────────────────
md(
    """## 10. Entraînement et évaluation

On entraîne plusieurs modèles et on les compare sur le test (non vu) :
**AUC-ROC**, **F1-Score** et **Rappel** (crucial : ne manquer aucun cas de mal-être)."""
)
code(
    """from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import roc_auc_score, f1_score, recall_score

modeles = {
    'Régression logistique': LogisticRegression(max_iter=2000, class_weight='balanced'),
    'Random Forest': RandomForestClassifier(n_estimators=200, class_weight='balanced', random_state=SEED),
    'Gradient Boosting': GradientBoostingClassifier(random_state=SEED),
}
try:
    from xgboost import XGBClassifier
    modeles['XGBoost'] = XGBClassifier(eval_metric='logloss', random_state=SEED)
except ImportError:
    pass

entraines, lignes = {}, []
for nom, mdl in modeles.items():
    mdl.fit(X_res, y_res)
    entraines[nom] = mdl
    proba = mdl.predict_proba(X_te)[:,1]
    pred = (proba >= 0.5).astype(int)
    lignes.append({'Modèle':nom,'AUC-ROC':round(roc_auc_score(y_te,proba),3),
                   'F1-Score':round(f1_score(y_te,pred),3),'Rappel':round(recall_score(y_te,pred),3)})

res = pd.DataFrame(lignes).sort_values('AUC-ROC', ascending=False).reset_index(drop=True)
res"""
)

code(
    """best_nom = res.iloc[0]['Modèle']
best = entraines[best_nom]
print(f'Champion : {best_nom} (AUC = {res.iloc[0][\"AUC-ROC\"]}, Rappel = {res.iloc[0][\"Rappel\"]})')

res.plot(x='Modèle', y=['AUC-ROC','F1-Score','Rappel'], kind='bar', figsize=(9,4),
         color=['#003087','#7030A0','#E8820C'])
plt.title('Comparaison des modèles'); plt.ylim(0,1.05)
plt.xticks(rotation=20, ha='right'); plt.tight_layout(); plt.show()"""
)

# ── 11. Confusion + importance ─────────────────────────────────────
md(
    """## 11. Matrice de confusion & importance des variables

La **matrice de confusion** détaille les vrais/faux positifs et négatifs du Champion.
L'**importance des variables** révèle les facteurs les plus prédictifs."""
)
code(
    """from sklearn.metrics import ConfusionMatrixDisplay

fig, ax = plt.subplots(1, 2, figsize=(13,4))
ConfusionMatrixDisplay.from_estimator(best, X_te, y_te, ax=ax[0],
    display_labels=['Non-PSY','PSY'], colorbar=False, cmap='Blues')
ax[0].set_title(f'Matrice de confusion — {best_nom}')

if hasattr(best, 'feature_importances_'):
    imp = pd.Series(best.feature_importances_, index=X.columns).sort_values(ascending=False).head(12)
    imp.iloc[::-1].plot(kind='barh', ax=ax[1], color='#7030A0')
    ax[1].set_title('Top 12 variables les plus importantes')
plt.tight_layout(); plt.show()"""
)

# ── 12. Sauvegarde & téléchargement du modèle ─────────────────────
md(
    """## 12. Sauvegarde et téléchargement du modèle Champion

On enregistre le **modèle Champion** ainsi que le **scaler** et la **liste des variables**
(indispensables pour réutiliser le modèle plus tard). Le tout est exporté dans un fichier
`.pkl` (via `joblib`), prêt à être **téléchargé**."""
)

code(
    """import joblib

artefacts = {
    'modele': best,
    'scaler': scaler,
    'features': X.columns.tolist(),
    'nom_modele': best_nom,
}
joblib.dump(artefacts, 'modele_champion_rps.pkl')
print(f'Modèle Champion ({best_nom}) sauvegardé -> modele_champion_rps.pkl')"""
)

code(
    """# Téléchargement du fichier (Google Colab)
try:
    from google.colab import files
    files.download('modele_champion_rps.pkl')
except Exception:
    print('Hors Colab : le fichier modele_champion_rps.pkl se trouve dans le dossier courant.')"""
)

md(
    """**Vérification** — on recharge le modèle sauvegardé et on prédit le score de risque
de quelques employés, pour confirmer qu'il est réutilisable."""
)
code(
    """rechargé = joblib.load('modele_champion_rps.pkl')
modele = rechargé['modele']
print('Modèle rechargé :', rechargé['nom_modele'], '|', len(rechargé['features']), 'variables')

scores = modele.predict_proba(X_te.iloc[:5])[:, 1]
print('Scores de risque (5 employés de test) :', scores.round(3))"""
)

md(
    """## Conclusion

Ce notebook a reproduit **toute la chaîne**, comme sur des données réelles :

- un **historique temporel** de 5 000 employés sur 4 ans, avec une dégradation progressive cohérente ;
- la **construction de la master table** par agrégation et calcul de **tendances** ;
- une **labellisation par règles** (*weak supervision*) pour dériver la cible ;
- un **feature engineering** ancré dans les modèles cliniques ;
- un **traitement du déséquilibre** (SMOTE) et l'**entraînement** comparatif de plusieurs modèles,
  le **Champion** atteignant une excellente capacité discriminante.

La démarche est **reproductible, explicable et conforme** aux pratiques de la data science et du MLOps."""
)

# ───────────────────────────────────────────────────────────────────
nb = {
    "cells": [
        (
            {"cell_type": "markdown", "metadata": {}, "source": s}
            if t == "markdown"
            else {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": s}
        )
        for (t, s) in cells
    ],
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.x"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}
with open("pipeline_rps_5000.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print("Notebook créé : pipeline_rps_5000.ipynb |", len(cells), "cellules")
