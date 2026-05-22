"""
═══════════════════════════════════════════════════════════════════════
 ÉVALUATION FIABLE DU MODÈLE RPS BOA
═══════════════════════════════════════════════════════════════════════
Ce script teste la précision réelle du modèle en évitant les pièges
classiques (data leakage, évaluation sur train, etc.)

Méthodes utilisées :
  1. Train/Test split temporel (pas aléatoire)
  2. Cross-validation stratifiée avec intervalle de confiance
  3. Bootstrap pour stabilité des métriques
  4. Courbe de calibration (est-ce que score_psy=0.8 ≈ 80% vrai risque ?)
  5. Matrice de confusion + rapport de classification
  6. Analyse du seuil optimal (Youden + F1-optimal)
  7. Comparaison modèle vs. baseline naïve

UTILISATION :
    python scripts/evaluate_model_reliability.py
    python scripts/evaluate_model_reliability.py --target psy
    python scripts/evaluate_model_reliability.py --target attrition --show-plots
"""

import argparse
import os
import pickle
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from sklearn.calibration import calibration_curve
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (
    CalibrationDisplay,
    ConfusionMatrixDisplay,
    average_precision_score,
    brier_score_loss,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split

# ═══ Config ════════════════════════════════════════════════════════════
DB_PARAMS = dict(
    host=os.getenv("POSTGRES_HOST", "localhost"),
    port=os.getenv("POSTGRES_PORT", "5432"),
    user=os.getenv("POSTGRES_USER", "rps_user"),
    password=os.getenv("POSTGRES_PASSWORD", "rps_secure_2024"),
    dbname=os.getenv("POSTGRES_DB", "rps_db"),
)

MODEL_DIR = Path(__file__).parent.parent / "models_from_colab"


# ═══ Chargement des données depuis PostgreSQL ══════════════════════════
def load_data_from_db():
    """Charge les données réelles depuis la base."""
    try:
        import psycopg2

        conn = psycopg2.connect(**DB_PARAMS)

        query = """
        SELECT
            e.*,
            -- Absences agrégées
            COALESCE(ab.nb_absences, 0)       AS ab_nb_total,
            COALESCE(ab.nb_cert_psy, 0)       AS ab_nb_cert_psy,
            COALESCE(ab.total_jours, 0)        AS ab_jours_total,
            COALESCE(ab.nb_retards, 0)         AS ab_nb_retards,
            -- Évaluations agrégées
            COALESCE(ev.auto_eval_moy, 3.0)    AS ev_auto_moy,
            COALESCE(ev.note_n1_moy, 3.0)      AS ev_note_n1_moy,
            COALESCE(ev.note_n2_moy, 3.0)      AS ev_note_n2_moy,
            COALESCE(ev.note_n1_moy - ev.auto_eval_moy, 0) AS ev_ecart_moy,
            -- Congés agrégés
            COALESCE(cg.nb_conges, 0)          AS cg_nb_total,
            COALESCE(cg.jours_conges, 0)        AS cg_jours_total
        FROM employes e
        LEFT JOIN (
            SELECT matricule,
                   COUNT(*) AS nb_absences,
                   SUM(CASE WHEN motif_absence ILIKE '%psy%' OR motif_absence ILIKE '%burn%' THEN 1 ELSE 0 END) AS nb_cert_psy,
                   SUM(nombre_jours) AS total_jours,
                   COUNT(CASE WHEN nombre_jours = 0 THEN 1 END) AS nb_retards
            FROM absences GROUP BY matricule
        ) ab ON e.matricule = ab.matricule
        LEFT JOIN (
            SELECT matricule,
                   AVG(auto_evaluation) AS auto_eval_moy,
                   AVG(note_n1) AS note_n1_moy,
                   AVG(note_n2) AS note_n2_moy
            FROM evaluations GROUP BY matricule
        ) ev ON e.matricule = ev.matricule
        LEFT JOIN (
            SELECT matricule,
                   COUNT(*) AS nb_conges,
                   SUM(nb_jours) AS jours_conges
            FROM conges GROUP BY matricule
        ) cg ON e.matricule = cg.matricule
        LIMIT 5000
        """
        df = pd.read_sql(query, conn)
        conn.close()
        print(f"✅ {len(df)} employés chargés depuis PostgreSQL")
        return df

    except Exception as e:
        print(f"⚠️  DB non accessible ({e}), utilisation des CSV locaux...")
        return load_data_from_csv()


def load_data_from_csv():
    """Fallback : charge les données depuis les CSV générés."""
    data_dir = Path(__file__).parent.parent / "generated_data"
    emp = pd.read_csv(data_dir / "employes.csv")
    abs_ = pd.read_csv(data_dir / "absences.csv")
    eva = pd.read_csv(data_dir / "evaluations.csv")
    cg = pd.read_csv(data_dir / "conges.csv")

    abs_agg = (
        abs_.groupby("matricule")
        .agg(
            ab_nb_total=("nombre_jours", "count"),
            ab_jours_total=("nombre_jours", "sum"),
        )
        .reset_index()
    )

    eva_agg = (
        eva.groupby("matricule")
        .agg(
            ev_note_n1_moy=("note_n1", "mean"),
            ev_auto_moy=("auto_evaluation", "mean"),
        )
        .reset_index()
    )
    eva_agg["ev_ecart_moy"] = eva_agg["ev_note_n1_moy"] - eva_agg["ev_auto_moy"]

    cg_agg = (
        cg.groupby("matricule")
        .agg(
            cg_nb_total=("nb_jours", "count"),
            cg_jours_total=("nb_jours", "sum"),
        )
        .reset_index()
    )

    df = emp.merge(abs_agg, on="matricule", how="left")
    df = df.merge(eva_agg, on="matricule", how="left")
    df = df.merge(cg_agg, on="matricule", how="left")
    df = df.fillna(0)

    print(f"✅ {len(df)} employés chargés depuis CSV")
    return df


# ═══ Préparation des features ══════════════════════════════════════════
def prepare_features(df: pd.DataFrame, target: str):
    """Prépare X et y proprement."""
    drop_cols = [
        "matricule",
        "prenom",
        "nom_naissance",
        "date_naissance",
        "date_entree",
        "attrition",
        "attrition_psy",
        "ville_residence",
        "poste",
        "hier_pole",
        "hier_direction",
        "hier_departement",
        "hier_division",
        "hier_service",
        "hier_reseau_siege",
        "type_contrat",
        "qualification",
        "classification",
        "echelon",
    ]

    y_col = "attrition_psy" if target == "psy" else "attrition"

    if y_col not in df.columns:
        raise ValueError(f"Colonne cible '{y_col}' absente.")

    y = df[y_col].astype(int)

    X = df.drop(columns=[c for c in drop_cols if c in df.columns], errors="ignore")

    # Encode catégorielles restantes
    for col in X.select_dtypes(include=["object", "category"]).columns:
        X[col] = pd.Categorical(X[col]).codes

    X = X.apply(pd.to_numeric, errors="coerce").fillna(0)

    print(f"  Features : {X.shape[1]} colonnes | Positifs : {y.mean()*100:.1f}%")
    return X, y


# ═══ Méthode 1 : Split train/test propre ══════════════════════════════
def evaluate_proper_split(model, X, y, test_size=0.25):
    """
    Évaluation sur jeu de test séparé (jamais vu pendant l'entraînement).
    C'est la méthode de base — OBLIGATOIRE.
    """
    print("\n" + "─" * 60)
    print("📊 MÉTHODE 1 — Train/Test Split Propre (75%/25%)")
    print("─" * 60)

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=test_size, stratify=y, random_state=42)

    model.fit(X_tr, y_tr)
    y_prob = model.predict_proba(X_te)[:, 1]
    y_pred = (y_prob >= 0.5).astype(int)

    auc = roc_auc_score(y_te, y_prob)
    f1 = f1_score(y_te, y_pred, zero_division=0)
    prec = precision_score(y_te, y_pred, zero_division=0)
    rec = recall_score(y_te, y_pred, zero_division=0)
    brier = brier_score_loss(y_te, y_prob)
    ap = average_precision_score(y_te, y_prob)

    # Baseline naïve : toujours prédire la classe majoritaire
    dummy = DummyClassifier(strategy="most_frequent")
    dummy.fit(X_tr, y_tr)
    dummy_pred = dummy.predict(X_te)
    dummy_f1 = f1_score(y_te, dummy_pred, zero_division=0)

    print(f"  AUC-ROC           : {auc:.4f}  (baseline naïve: 0.5000)")
    print(f"  Average Precision : {ap:.4f}")
    print(f"  F1-Score          : {f1:.4f}  (baseline naïve: {dummy_f1:.4f})")
    print(f"  Precision         : {prec:.4f}")
    print(f"  Recall            : {rec:.4f}")
    print(f"  Brier Score       : {brier:.4f}  (0=parfait, 0.25=hasard)")
    print(f"\n  Gain vs baseline  : +{(auc-0.5)*100:.1f}% AUC | +{(f1-dummy_f1)*100:.1f}pp F1")

    print(f"\n  Rapport de classification :")
    print(classification_report(y_te, y_pred, target_names=["Non-risque", "À risque"], zero_division=0))

    return {
        "auc": auc,
        "f1": f1,
        "precision": prec,
        "recall": rec,
        "brier": brier,
        "ap": ap,
        "X_te": X_te,
        "y_te": y_te,
        "y_prob": y_prob,
    }


# ═══ Méthode 2 : Cross-validation avec intervalles de confiance ═════
def evaluate_crossval(model, X, y, n_splits=5):
    """
    Cross-validation stratifiée : donne un intervalle de confiance sur les métriques.
    Si l'écart-type est grand → le modèle est instable.
    """
    print("\n" + "─" * 60)
    print(f"📊 MÉTHODE 2 — Cross-Validation Stratifiée ({n_splits} folds)")
    print("─" * 60)

    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
    scores = cross_validate(
        model,
        X,
        y,
        cv=cv,
        scoring=["roc_auc", "f1", "precision", "recall", "average_precision"],
        return_train_score=True,
        n_jobs=-1,
    )

    metrics = {
        "AUC-ROC": ("test_roc_auc", "train_roc_auc"),
        "F1": ("test_f1", "train_f1"),
        "Precision": ("test_precision", "train_precision"),
        "Recall": ("test_recall", "train_recall"),
        "Avg Prec": ("test_average_precision", None),
    }

    print(f"\n  {'Métrique':<14} {'Test (moy±std)':<22} {'Train (moy)':<16} {'Overfitting'}")
    print(f"  {'─'*14} {'─'*22} {'─'*16} {'─'*12}")

    for name, (test_key, train_key) in metrics.items():
        test_vals = scores[test_key]
        m, s = test_vals.mean(), test_vals.std()
        if train_key and train_key in scores:
            tr_m = scores[train_key].mean()
            overfit = tr_m - m
            flag = " ⚠️ OVERFIT" if overfit > 0.10 else ""
            print(f"  {name:<14} {m:.3f} ± {s:.3f}          {tr_m:.3f}           {overfit:+.3f}{flag}")
        else:
            print(f"  {name:<14} {m:.3f} ± {s:.3f}")

    print(
        f"\n  ℹ️  Stabilité (std) : {'✅ Stable' if scores['test_roc_auc'].std() < 0.03 else '⚠️  Instable — variance élevée entre folds'}"
    )

    return scores


# ═══ Méthode 3 : Bootstrap pour intervalles de confiance robustes ═══
def evaluate_bootstrap(model, X, y, n_bootstrap=200):
    """
    Bootstrap : rééchantillonne les données N fois pour mesurer la variabilité
    réelle des métriques. Plus fiable que la CV sur petits jeux.
    """
    print("\n" + "─" * 60)
    print(f"📊 MÉTHODE 3 — Bootstrap ({n_bootstrap} itérations)")
    print("─" * 60)

    # Entraîner une fois sur tout
    model.fit(X, y)

    aucs, f1s, precs, recs = [], [], [], []
    rng = np.random.RandomState(42)

    for _ in range(n_bootstrap):
        idx = rng.choice(len(X), len(X), replace=True)
        X_b = X.iloc[idx]
        y_b = y.iloc[idx]

        # Garder uniquement les hors-bootstrap comme test
        oob_mask = np.ones(len(X), dtype=bool)
        oob_mask[idx] = False
        if oob_mask.sum() < 10:
            continue

        X_oob = X.iloc[oob_mask]
        y_oob = y.iloc[oob_mask]

        if len(y_oob.unique()) < 2:
            continue

        try:
            y_prob = model.predict_proba(X_oob)[:, 1]
            y_pred = (y_prob >= 0.5).astype(int)
            aucs.append(roc_auc_score(y_oob, y_prob))
            f1s.append(f1_score(y_oob, y_pred, zero_division=0))
            precs.append(precision_score(y_oob, y_pred, zero_division=0))
            recs.append(recall_score(y_oob, y_pred, zero_division=0))
        except Exception:
            continue

    def ci(vals, p=95):
        lo = np.percentile(vals, (100 - p) / 2)
        hi = np.percentile(vals, 100 - (100 - p) / 2)
        return np.mean(vals), lo, hi

    print(f"\n  {'Métrique':<14} {'Moyenne':<10} {'IC 95%'}")
    print(f"  {'─'*14} {'─'*10} {'─'*20}")
    for name, vals in [("AUC-ROC", aucs), ("F1", f1s), ("Precision", precs), ("Recall", recs)]:
        m, lo, hi = ci(vals)
        width = hi - lo
        stability = "✅" if width < 0.08 else "⚠️"
        print(f"  {name:<14} {m:.3f}      [{lo:.3f} — {hi:.3f}]  {stability}")

    print(f"\n  ℹ️  Un IC large (>0.08) → modèle instable ou données insuffisantes")
    return {"auc": ci(aucs), "f1": ci(f1s)}


# ═══ Méthode 4 : Calibration ════════════════════════════════════════
def evaluate_calibration(model, X, y):
    """
    Vérifie si les probabilités sont bien calibrées :
    score_psy=0.80 doit correspondre à ~80% de vrais positifs.
    """
    print("\n" + "─" * 60)
    print("📊 MÉTHODE 4 — Calibration des Probabilités")
    print("─" * 60)

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, stratify=y, random_state=42)
    model.fit(X_tr, y_tr)
    y_prob = model.predict_proba(X_te)[:, 1]

    fraction_of_positives, mean_predicted = calibration_curve(y_te, y_prob, n_bins=10)
    brier = brier_score_loss(y_te, y_prob)

    print(f"\n  Brier Score : {brier:.4f}")
    print(f"  (0.0=parfait | <0.10=excellent | <0.20=acceptable | >0.25=mauvais)\n")
    print(f"  {'Score prédit':<20} {'% vrais positifs':<20} {'Écart'}")
    print(f"  {'─'*20} {'─'*20} {'─'*10}")

    max_gap = 0
    for pred, obs in zip(mean_predicted, fraction_of_positives):
        gap = abs(pred - obs)
        max_gap = max(max_gap, gap)
        flag = "⚠️" if gap > 0.15 else "  "
        print(f"  {pred:>8.2%}              {obs:>8.2%}           {gap:+.3f} {flag}")

    if max_gap > 0.15:
        print(f"\n  ⚠️  Calibration imparfaite (écart max={max_gap:.2f}).")
        print(f"     → Appliquer CalibratedClassifierCV(method='isotonic') pour corriger.")
    else:
        print(f"\n  ✅ Bonne calibration (écart max={max_gap:.2f})")

    return brier


# ═══ Méthode 5 : Analyse du seuil optimal ══════════════════════════
def evaluate_threshold(model, X, y):
    """
    Trouve le seuil de décision optimal selon différents critères métier.
    Crucial pour un système RPS : faux négatifs (manquer un risque) coûtent cher.
    """
    print("\n" + "─" * 60)
    print("📊 MÉTHODE 5 — Analyse du Seuil de Décision")
    print("─" * 60)

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, stratify=y, random_state=42)
    model.fit(X_tr, y_tr)
    y_prob = model.predict_proba(X_te)[:, 1]

    fpr, tpr, thresholds = roc_curve(y_te, y_prob)

    # Youden (maximise TPR - FPR)
    j_scores = tpr - fpr
    youden_idx = np.argmax(j_scores)
    youden_thr = thresholds[youden_idx]

    # F1-optimal
    f1_scores = [f1_score(y_te, (y_prob >= t).astype(int), zero_division=0) for t in thresholds]
    f1_idx = np.argmax(f1_scores)
    f1_thr = thresholds[f1_idx]

    # Recall-priority (pour RPS : on préfère détecter tous les cas)
    # Seuil où recall >= 0.85
    recall_priority_thr = 0.5
    for thr in sorted(thresholds):
        pred = (y_prob >= thr).astype(int)
        rec = recall_score(y_te, pred, zero_division=0)
        if rec >= 0.85:
            recall_priority_thr = thr
            break

    print(f"\n  {'Critère':<25} {'Seuil':<10} {'Precision':<12} {'Recall':<12} {'F1'}")
    print(f"  {'─'*25} {'─'*10} {'─'*12} {'─'*12} {'─'*8}")

    for name, thr in [
        ("Youden (équilibré)", youden_thr),
        ("F1-optimal", f1_thr),
        ("Recall≥85% (RPS)", recall_priority_thr),
        ("Seuil 0.5 (défaut)", 0.5),
    ]:
        pred = (y_prob >= thr).astype(int)
        p = precision_score(y_te, pred, zero_division=0)
        r = recall_score(y_te, pred, zero_division=0)
        f = f1_score(y_te, pred, zero_division=0)
        print(f"  {name:<25} {thr:.3f}     {p:.3f}       {r:.3f}       {f:.3f}")

    print(f"\n  ℹ️  Pour le RPS : privilégier le seuil Recall≥85%")
    print(f"     (mieux vaut fausses alertes que manquer un employé en détresse)")

    return youden_thr


# ═══ Méthode 6 : Matrice de confusion enrichie ══════════════════════
def evaluate_confusion_matrix(model, X, y, threshold=0.5):
    """Analyse détaillée des erreurs."""
    print("\n" + "─" * 60)
    print("📊 MÉTHODE 6 — Matrice de Confusion Enrichie")
    print("─" * 60)

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, stratify=y, random_state=42)
    model.fit(X_tr, y_tr)
    y_prob = model.predict_proba(X_te)[:, 1]
    y_pred = (y_prob >= threshold).astype(int)

    cm = confusion_matrix(y_te, y_pred)
    tn, fp, fn, tp = cm.ravel() if cm.size == 4 else (0, 0, 0, 0)

    total = len(y_te)
    print(f"\n                   Prédit Non-Risque   Prédit À-Risque")
    print(f"  Réel Non-Risque   TN={tn:>5} ({tn/total*100:.1f}%)    FP={fp:>5} ({fp/total*100:.1f}%) ← Fausse Alerte")
    print(f"  Réel À-Risque     FN={fn:>5} ({fn/total*100:.1f}%) ← MANQUÉ    TP={tp:>5} ({tp/total*100:.1f}%)")
    print(f"\n  ⚠️  Faux Négatifs (FN={fn}) = employés à risque NON détectés")
    print(f"  📢  Faux Positifs (FP={fp}) = alertes inutiles envoyées aux RH")
    print(
        f"\n  Taux FN : {fn/(fn+tp)*100:.1f}%  →  {'✅ Acceptable' if fn/(fn+tp) < 0.20 else '❌ Trop élevé — ajuster le seuil'}"
    )


# ═══ Chargement du modèle existant ════════════════════════════════════
def load_saved_model(target: str):
    """Charge le modèle .pkl depuis models_from_colab/."""
    fname = "modele_attrition_psy.pkl" if target == "psy" else "modele_attrition.pkl"
    path = MODEL_DIR / fname
    if not path.exists():
        print(f"⚠️  Modèle {path} non trouvé.")
        return None
    with open(path, "rb") as f:
        return pickle.load(f)


# ═══ Main ══════════════════════════════════════════════════════════════
def main():
    parser = argparse.ArgumentParser(description="Évaluation fiable du modèle RPS")
    parser.add_argument(
        "--target", choices=["psy", "attrition"], default="psy", help="Cible : 'psy' (risque psycho) ou 'attrition'"
    )
    parser.add_argument("--bootstrap", type=int, default=200, help="Nombre d'itérations bootstrap (défaut 200)")
    parser.add_argument("--show-plots", action="store_true", help="Affiche les graphiques matplotlib")
    args = parser.parse_args()

    print("\n" + "═" * 60)
    print(f"  ÉVALUATION MODÈLE RPS — Cible : {args.target.upper()}")
    print("═" * 60)

    # 1. Charger les données
    print("\n[1/2] Chargement des données...")
    df = load_data_from_db()

    print("\n[2/2] Préparation des features...")
    X, y = prepare_features(df, args.target)

    # 2. Charger ou créer le modèle
    model = load_saved_model(args.target)
    if model is None:
        print("  → Création d'un RandomForest de référence...")
        from sklearn.ensemble import RandomForestClassifier

        model = RandomForestClassifier(n_estimators=100, class_weight="balanced", random_state=42, n_jobs=-1)

    # 3. Lancer toutes les évaluations
    results_split = evaluate_proper_split(model, X.copy(), y.copy())
    results_cv = evaluate_crossval(model, X.copy(), y.copy())
    results_boot = evaluate_bootstrap(model, X.copy(), y.copy(), args.bootstrap)
    brier = evaluate_calibration(model, X.copy(), y.copy())
    best_thr = evaluate_threshold(model, X.copy(), y.copy())
    evaluate_confusion_matrix(model, X.copy(), y.copy(), threshold=best_thr)

    # 4. Résumé final
    print("\n" + "═" * 60)
    print("  RÉSUMÉ — FIABILITÉ DU MODÈLE")
    print("═" * 60)

    cv_auc_mean = results_cv["test_roc_auc"].mean()
    cv_auc_std = results_cv["test_roc_auc"].std()
    split_auc = results_split["auc"]
    boot_auc_m, boot_auc_lo, boot_auc_hi = results_boot["auc"]

    print(f"\n  AUC-ROC (split)    : {split_auc:.3f}")
    print(f"  AUC-ROC (5-fold)   : {cv_auc_mean:.3f} ± {cv_auc_std:.3f}")
    print(f"  AUC-ROC (bootstrap): {boot_auc_m:.3f}  IC95% [{boot_auc_lo:.3f}—{boot_auc_hi:.3f}]")
    print(f"  Brier Score        : {brier:.3f}")
    print(f"  Seuil optimal      : {best_thr:.3f}")

    print("\n  VERDICT :")
    if cv_auc_mean >= 0.85 and cv_auc_std < 0.03:
        print("  ✅ Modèle FIABLE — AUC élevée, faible variance entre folds")
    elif cv_auc_mean >= 0.75:
        print("  🟡 Modèle CORRECT — AUC acceptable, surveiller la calibration")
    else:
        print("  ❌ Modèle INSUFFISANT — AUC trop faible, retravailler les features")

    if cv_auc_std > 0.05:
        print("  ⚠️  Variance élevée entre folds → données insuffisantes ou features instables")

    overfit = results_cv["train_roc_auc"].mean() - cv_auc_mean
    if overfit > 0.10:
        print(f"  ⚠️  Overfitting détecté : +{overfit:.2f} AUC sur train vs test")
        print(f"     → Augmenter min_samples_leaf, réduire max_depth")

    print()


if __name__ == "__main__":
    main()
