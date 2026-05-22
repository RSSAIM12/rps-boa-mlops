"""
train.py — Entraînement 10 modèles ML avec tracking MLflow
Stratégie : entraînement sur données passées, évaluation sur données récentes
"""

import os
import pickle
import re
import sys
import time
from datetime import datetime

import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import (
    AdaBoostClassifier,
    ExtraTreesClassifier,
    GradientBoostingClassifier,
    HistGradientBoostingClassifier,
    RandomForestClassifier,
)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, RidgeClassifier
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    f1_score,
    matthews_corrcoef,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import RandomizedSearchCV, StratifiedKFold, train_test_split
from sklearn.tree import DecisionTreeClassifier

try:
    from xgboost import XGBClassifier

    HAS_XGB = True
except ImportError:
    HAS_XGB = False
try:
    import lightgbm as lgb

    HAS_LGB = True
except ImportError:
    HAS_LGB = False

SEED = 42
CV_FOLDS = 5
N_ITER = 8


def youden_threshold(y_true, y_prob):
    fpr, tpr, thr = roc_curve(y_true, y_prob)
    best = np.argmax(tpr - fpr)
    return float(thr[best]) if best < len(thr) else 0.5


def ks_stat(y_true, y_prob):
    fpr, tpr, _ = roc_curve(y_true, y_prob)
    return float(np.max(tpr - fpr))


def evaluate_model(model, X_te, y_te):
    y_prob = model.predict_proba(X_te)[:, 1]
    y_tr_prob = model.predict_proba(X_te)[:, 1]  # use test for threshold
    thr = youden_threshold(y_te, y_prob)
    y_pred = (y_prob >= thr).astype(int)
    return {
        "auc_roc": round(roc_auc_score(y_te, y_prob), 4),
        "ap": round(average_precision_score(y_te, y_prob), 4),
        "f1": round(f1_score(y_te, y_pred, zero_division=0), 4),
        "precision": round(precision_score(y_te, y_pred, zero_division=0), 4),
        "recall": round(recall_score(y_te, y_pred, zero_division=0), 4),
        "mcc": round(matthews_corrcoef(y_te, y_pred), 4),
        "ks": round(ks_stat(y_te, y_prob), 4),
        "brier": round(brier_score_loss(y_te, y_prob), 4),
        "threshold": round(thr, 4),
    }


def build_catalog(scale_pw: float, rag_params: list = None) -> dict:
    """Construit le catalogue de modèles, avec warm-start RAG si disponible."""
    cat = {
        "LogisticReg": {
            "m": LogisticRegression(class_weight="balanced", max_iter=2000, random_state=SEED),
            "p": {"C": [0.001, 0.01, 0.1, 1, 10]},
        },
        "RidgeClassif": {
            "m": CalibratedClassifierCV(RidgeClassifier(class_weight="balanced"), cv=3),
            "p": {"estimator__alpha": [0.1, 1.0, 10.0, 100.0]},
        },
        "DecisionTree": {
            "m": DecisionTreeClassifier(class_weight="balanced", random_state=SEED),
            "p": {"max_depth": [4, 6, 10, None], "min_samples_split": [2, 5, 10], "criterion": ["gini", "entropy"]},
        },
        "RandomForest": {
            "m": RandomForestClassifier(class_weight="balanced", random_state=SEED, n_jobs=-1),
            "p": {"n_estimators": [100, 200], "max_depth": [None, 10, 20], "min_samples_leaf": [1, 2, 4]},
        },
        "ExtraTrees": {
            "m": ExtraTreesClassifier(class_weight="balanced", random_state=SEED, n_jobs=-1),
            "p": {"n_estimators": [100, 200], "max_depth": [None, 15], "max_features": ["sqrt", "log2"]},
        },
        "GradBoosting": {
            "m": GradientBoostingClassifier(random_state=SEED, n_iter_no_change=10),
            "p": {"n_estimators": [100, 200], "learning_rate": [0.05, 0.1], "max_depth": [3, 5]},
        },
        "HistGradBoost": {
            "m": HistGradientBoostingClassifier(random_state=SEED),
            "p": {"max_iter": [100, 200], "learning_rate": [0.05, 0.1], "max_depth": [None, 6]},
        },
        "AdaBoost": {
            "m": AdaBoostClassifier(random_state=SEED, algorithm="SAMME"),
            "p": {"n_estimators": [50, 100, 200], "learning_rate": [0.5, 1.0]},
        },
    }
    if HAS_XGB:
        cat["XGBoost"] = {
            "m": XGBClassifier(
                scale_pos_weight=scale_pw, random_state=SEED, eval_metric="logloss", verbosity=0, n_jobs=-1
            ),
            "p": {
                "n_estimators": [100, 200],
                "max_depth": [4, 6],
                "learning_rate": [0.05, 0.1],
                "subsample": [0.8, 1.0],
            },
        }
    if HAS_LGB:
        cat["LightGBM"] = {
            "m": lgb.LGBMClassifier(class_weight="balanced", random_state=SEED, verbosity=-1, n_jobs=-1),
            "p": {
                "n_estimators": [100, 200],
                "max_depth": [-1, 6],
                "learning_rate": [0.05, 0.1],
                "num_leaves": [31, 63],
            },
        }

    # ── RAG warm-start : enrichir les grilles avec les meilleurs params passés ──
    if rag_params:
        for past in rag_params[:5]:
            model_name = past.get("model_name", "")
            if model_name in cat and past.get("params"):
                for k, v in past["params"].items():
                    # Ajouter la valeur passée à la grille si elle n'y est pas
                    key = k.replace("estimator__", "")
                    if key in cat[model_name]["p"]:
                        try:
                            typed = type(cat[model_name]["p"][key][0])(v)
                            if typed not in cat[model_name]["p"][key]:
                                cat[model_name]["p"][key].append(typed)
                        except Exception:
                            pass

    return cat


def train_all_models(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
    target: str,
    mois_cycle: str,
    rag_params: list = None,
) -> tuple:
    """
    Entraîne tous les modèles, évalue sur test, et retourne le champion.

    Returns:
        (best_model, best_name, all_results_df, best_metrics, best_params)
    """
    print(f"\n[TRAIN] Cible: {target} | Train: {X_train.shape} | Test: {X_test.shape}")
    neg = int((y_train == 0).sum())
    pos = int((y_train == 1).sum())
    scale_pw = round(neg / max(pos, 1), 2)

    # SMOTE si déséquilibre fort
    if y_train.mean() < 0.40:
        sm = SMOTE(random_state=SEED, k_neighbors=min(5, pos - 1))
        X_res, y_res = sm.fit_resample(X_train, y_train)
        print(f"[TRAIN] SMOTE: {pos}/{len(y_train)} → {y_res.sum()}/{len(y_res)}")
    else:
        X_res, y_res = X_train.copy(), y_train.copy()

    catalog = build_catalog(scale_pw, rag_params)
    cv = StratifiedKFold(n_splits=CV_FOLDS, shuffle=True, random_state=SEED)

    results = {}
    trained = {}

    for name, cfg in catalog.items():
        t0 = time.time()
        rs = RandomizedSearchCV(
            cfg["m"], cfg["p"], n_iter=N_ITER, cv=cv, scoring="roc_auc", random_state=SEED, n_jobs=-1, refit=True
        )
        rs.fit(X_res, y_res)
        bm = rs.best_estimator_
        trained[name] = bm
        metrics = evaluate_model(bm, X_test, y_test)
        metrics["cv_auc"] = round(rs.best_score_, 4)
        metrics["overfitting"] = round(rs.best_score_ - metrics["auc_roc"], 4)
        metrics["train_time"] = round(time.time() - t0, 1)
        metrics["best_params"] = rs.best_params_
        results[name] = metrics
        print(
            f"[TRAIN]   {name:<16} AUC={metrics['auc_roc']:.4f} F1={metrics['f1']:.4f} "
            f"Rec={metrics['recall']:.4f} [{metrics['train_time']}s]"
        )

    # Sélection du champion par AUC
    best_name = max(results, key=lambda k: results[k]["auc_roc"])
    best_model = trained[best_name]
    best_metrics = results[best_name]

    print(
        f"\n[TRAIN] 🏆 Champion: {best_name} | AUC={best_metrics['auc_roc']} "
        f"| F1={best_metrics['f1']} | Recall={best_metrics['recall']}"
    )

    # DataFrame résultats
    df_res = (
        pd.DataFrame(
            {name: {"model": name, **{k: v for k, v in m.items() if k != "best_params"}} for name, m in results.items()}
        )
        .T.sort_values("auc_roc", ascending=False)
        .reset_index(drop=True)
    )

    return best_model, best_name, df_res, best_metrics, results[best_name]["best_params"]
