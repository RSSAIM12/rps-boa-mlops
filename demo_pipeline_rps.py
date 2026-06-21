# -*- coding: utf-8 -*-
"""
demo_pipeline_rps.py — Pipeline complet RPS de bout en bout (Colab-ready)
=========================================================================
Démonstration reproductible, dans un SEUL fichier, de toute la chaîne :

  1. Génération d'un jeu de données représentatif (structure HR Access)
  2. LABELLISATION des départs psychosociaux (weak supervision, par règles)
  3. Analyse exploratoire (EDA)
  4. Feature engineering (scores composites)
  5. Pré-traitement (encodage, imputation, normalisation)
  6. Gestion du déséquilibre (SMOTE) + split train/test
  7. Entraînement de plusieurs modèles
  8. Résultats (AUC, F1, Rappel) + sélection du meilleur modèle

Aucune dépendance à PostgreSQL : tourne directement dans Google Colab.
Dépendances : pandas, numpy, scikit-learn, imbalanced-learn (xgboost optionnel).
"""

import numpy as np
import pandas as pd

SEED = 42
np.random.seed(SEED)


# =====================================================================
# 1) GÉNÉRATION D'UN JEU DE DONNÉES REPRÉSENTATIF
# =====================================================================
def generer_donnees(n=3000):
    """Génère des collaborateurs avec un comportement réaliste.
    NB : on ne fixe PAS directement l'étiquette psychosociale ; on génère
    des signaux comportementaux, et l'étiquette sera DÉRIVÉE plus tard
    par une règle de labellisation (weak supervision)."""
    print(f"[1] Génération de {n} collaborateurs...")
    df = pd.DataFrame({"matricule": [f"M{i:05d}" for i in range(n)]})

    # Variables administratives
    df["sexe"] = np.random.choice(["M", "F"], n, p=[0.55, 0.45])
    df["age"] = np.random.randint(24, 60, n)
    df["anciennete_ans"] = np.clip(df["age"] - 24 - np.random.randint(0, 8, n), 0.5, 35).round(1)
    df["salaire_brut_mad"] = np.random.randint(6000, 40000, n)
    df["reseau_siege"] = np.random.choice(["Reseau", "Siege"], n, p=[0.65, 0.35])
    df["type_contrat"] = np.random.choice(["CDI", "CDD"], n, p=[0.9, 0.1])

    # ── Départ : ~12 % des employés ont quitté l'entreprise ───────────
    df["a_quitte"] = np.random.binomial(1, 0.12, n)

    # Niveau de mal-être latent (caché) — plus élevé chez une partie des partants
    malaise = np.zeros(n)
    partants = df["a_quitte"] == 1
    # parmi les partants, ~45 % ont un mal-être élevé
    malaise[partants] = np.random.choice([0, 1], partants.sum(), p=[0.55, 0.45])

    # ── Signaux comportementaux (fonction du mal-être + bruit) ────────
    # Absences maladie (MAL/MAN/MAI)
    df["nb_abs_maladie"] = np.random.poisson(2 + 4 * malaise, n)
    # Certificats psychiatriques (surtout si mal-être)
    df["nb_cert_psy"] = np.random.poisson(0.1 + 2.5 * malaise, n)
    # Retards matinaux
    df["nb_retards"] = np.random.poisson(1 + 5 * malaise, n)
    # Évaluation N+1 (1 à 5) — plus basse si mal-être
    df["note_n1"] = np.clip(np.round(4 - 1.5 * malaise + np.random.normal(0, 0.5, n), 1), 1, 5)
    # Écart auto-évaluation / N+1 (sentiment de non-reconnaissance)
    df["ecart_auto_n1"] = np.round(0.2 + 1.2 * malaise + np.random.normal(0, 0.4, n), 2)
    # Tendance temporelle des absences (pente)
    df["pente_absences"] = np.round(0.5 + 6 * malaise + np.random.normal(0, 2, n), 2)
    # Engagement : formations, missions, mobilités, solde congés
    df["nb_formations"] = np.random.poisson(np.clip(4 - 2 * malaise, 0, None), n)
    df["nb_missions"] = np.random.poisson(np.clip(3 - 1.5 * malaise, 0, None), n)
    df["nb_mobilites"] = np.random.poisson(0.6, n)
    df["solde_conges"] = np.clip(np.round(22 - 10 * malaise + np.random.normal(0, 4, n)), 0, 40)
    df["annee_depart"] = np.where(partants, np.random.choice([2021, 2022, 2023, 2024], n), 0)

    return df


# =====================================================================
# 2) LABELLISATION (WEAK SUPERVISION — règle / labeling function)
# =====================================================================
def labelliser(df):
    """Dérive la cible Attrition_PSY à partir des signaux comportementaux.
    Règle ancrée dans les modèles cliniques : un départ est psychosocial
    si un faisceau de signaux est présent avant le départ."""
    print("[2] Labellisation des départs psychosociaux (weak supervision)...")
    regle = (df["a_quitte"] == 1) & (df["nb_cert_psy"] >= 1) & ((df["nb_abs_maladie"] >= 3) | (df["nb_retards"] >= 4))
    # petit bruit d'étiquetage (~5 %) pour un problème non trivial
    bruit = np.random.binomial(1, 0.05, len(df)).astype(bool)
    df["Attrition_PSY"] = (regle ^ (bruit & (df["a_quitte"] == 1))).astype(int)
    n_psy = int(df["Attrition_PSY"].sum())
    print(f"    -> {n_psy} départs psychosociaux identifiés " f"({100*n_psy/len(df):.1f} % de l'effectif)")
    return df


# =====================================================================
# 3) ANALYSE EXPLORATOIRE (EDA)
# =====================================================================
def eda(df):
    print("[3] Analyse exploratoire...")
    print("    Répartition de la cible :")
    print(df["Attrition_PSY"].value_counts().rename({0: "Non-PSY", 1: "PSY"}).to_string())
    print("\n    Taux de départs PSY par année :")
    partis = df[df["a_quitte"] == 1]
    tab = partis.groupby("annee_depart")["Attrition_PSY"].agg(["count", "sum"])
    tab["taux_%"] = (100 * tab["sum"] / tab["count"]).round(1)
    print(tab.to_string())
    print("\n    Moyenne des signaux selon la cible :")
    print(
        df.groupby("Attrition_PSY")[["nb_cert_psy", "nb_abs_maladie", "nb_retards", "note_n1"]]
        .mean()
        .round(2)
        .to_string()
    )


# =====================================================================
# 4) FEATURE ENGINEERING (scores composites)
# =====================================================================
def feature_engineering(df):
    print("[4] Feature engineering (scores composites)...")
    df = df.copy()
    df["feat_stress_score"] = (
        (
            df["pente_absences"].clip(-5, 30) * 0.25
            + (df["nb_cert_psy"] / df["nb_abs_maladie"].clip(lower=1)).clip(0, 1) * 20 * 0.20
            + df["nb_retards"].clip(0, 50) * 0.15
            + df["ecart_auto_n1"].clip(-3, 3) * 3 * 0.20
            + (5 - df["note_n1"].clip(1, 5)) * 3 * 0.20
        )
        .clip(0, 100)
        .round(2)
    )

    df["feat_desengagement"] = (
        (
            (10 - df["nb_formations"].clip(0, 10)) * 0.3
            + (10 - df["nb_missions"].clip(0, 10)) * 0.2
            + (30 - df["solde_conges"].clip(0, 30)).clip(lower=0) * 0.3
        )
        .clip(0, 100)
        .round(2)
    )

    df["feat_instabilite"] = (df["nb_mobilites"] * 0.5 + df["nb_retards"].clip(0, 20) * 0.5).clip(0, 100).round(2)
    return df


# =====================================================================
# 5) PRÉ-TRAITEMENT
# =====================================================================
def preprocess(df):
    print("[5] Pré-traitement (encodage + normalisation)...")
    from sklearn.preprocessing import StandardScaler

    y = df["Attrition_PSY"]
    drop = ["matricule", "Attrition_PSY", "a_quitte", "annee_depart"]
    X = df.drop(columns=drop)
    X = pd.get_dummies(X, columns=["sexe", "reseau_siege", "type_contrat"], drop_first=True)

    scaler = StandardScaler()
    X[X.columns] = scaler.fit_transform(X)
    print(f"    -> {X.shape[1]} variables en entrée du modèle")
    return X, y


# =====================================================================
# 6-7-8) SMOTE + ENTRAÎNEMENT + RÉSULTATS
# =====================================================================
def entrainer(X, y):
    print("[6] SMOTE + split train/test...")
    from imblearn.over_sampling import SMOTE
    from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import f1_score, recall_score, roc_auc_score
    from sklearn.model_selection import train_test_split

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
    X_res, y_res = SMOTE(random_state=SEED).fit_resample(X_tr, y_tr)
    print(f"    Train: {X_tr.shape} | après SMOTE: {X_res.shape} " f"(positifs: {int(y_res.sum())})")

    modeles = {
        "Régression logistique": LogisticRegression(max_iter=2000, class_weight="balanced"),
        "Random Forest": RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=SEED),
        "Gradient Boosting": GradientBoostingClassifier(random_state=SEED),
    }
    try:
        from xgboost import XGBClassifier

        modeles["XGBoost"] = XGBClassifier(eval_metric="logloss", random_state=SEED)
    except ImportError:
        print("    (XGBoost non installé — ignoré)")

    print("\n[7] Entraînement et évaluation...\n")
    resultats = []
    for nom, m in modeles.items():
        m.fit(X_res, y_res)
        proba = m.predict_proba(X_te)[:, 1]
        pred = (proba >= 0.5).astype(int)
        resultats.append(
            {
                "Modèle": nom,
                "AUC-ROC": round(roc_auc_score(y_te, proba), 3),
                "F1-Score": round(f1_score(y_te, pred), 3),
                "Rappel": round(recall_score(y_te, pred), 3),
            }
        )

    res = pd.DataFrame(resultats).sort_values("AUC-ROC", ascending=False)
    print("[8] RÉSULTATS DE L'ENTRAÎNEMENT")
    print("=" * 55)
    print(res.to_string(index=False))
    print("=" * 55)
    best = res.iloc[0]
    print(f"\n[CHAMPION] Meilleur modèle (Champion) : {best['Modèle']} " f"(AUC = {best['AUC-ROC']})")
    return res


# =====================================================================
# MAIN
# =====================================================================
if __name__ == "__main__":
    df = generer_donnees(n=3000)
    df = labelliser(df)
    eda(df)
    df = feature_engineering(df)
    X, y = preprocess(df)
    entrainer(X, y)
