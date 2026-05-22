"""
pipeline.py — Preprocessing complet pour le pipeline RPS BOA, aligné sur Colab
"""

import logging
import re

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import LabelEncoder, StandardScaler

log = logging.getLogger(__name__)

# Colonnes qui nécessitent un LabelEncoding (basé sur les artifacts Colab)
LABEL_COLS = [
    "ville_residence",
    "qualification",
    "classification",
    "echelon",
    "gr_qual",
    "gr_classif",
    "gr_echelon",
    "dip_niveau",
    "dip_specialite",
]

# Colonnes pour OneHotEncoding (pd.get_dummies)
OHE_COLS = [
    "sexe",
    "situation_familiale",
    "niveau_etudes",
    "typedecontrat",
    "classe_salaire",
    "tranche_anc",
    "tranche_age",
]

DROP_COLS = [
    "matricule",
    "nom_naissance",
    "prenom",
    "date_naissance",
    "date_entree",
    "date_sortie_adm",
    "mot_situation_sortie",
    "annee_depart",
    "created_at",
    "updated_at",
    "identifiant_emploi",
    "poste",
    "unite_organisat",
    "niveau_direction",
    "attrition",
    "attrition_psy",
    "niveau_pole",
    "id_departement",
]


def normalize_columns(df):
    """S'assure que les colonnes sont en minuscules pour matcher le format des modèles."""
    return df.rename(columns={c: c.lower() for c in df.columns})


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Feature engineering avancé à partir de la master table."""
    df = df.copy()

    # Age & ancienneté (calcul si absents)
    if "date_naissance" in df.columns and "age" not in df.columns:
        df["age"] = (
            (pd.Timestamp("2025-01-01") - pd.to_datetime(df["date_naissance"], errors="coerce")).dt.days / 365.25
        ).round(1)
    if "date_entree" in df.columns and "anciennete_ans" not in df.columns:
        df["anciennete_ans"] = (
            (pd.Timestamp("2025-01-01") - pd.to_datetime(df["date_entree"], errors="coerce")).dt.days / 365.25
        ).round(2)

    # Convert to Colab naming BEFORE creating composite features
    df = normalize_columns(df)

    # ── Features composites RPS (Model expected names) ────────────────────
    df["feat_stress_score"] = (
        df["ab_pente_temporelle"].clip(-5, 30) * 0.25
        + (df["ab_nb_cert_psy"] / df["ab_nb_total"].clip(lower=1)).clip(0, 1) * 20 * 0.20
        + df["ab_nb_retards"].clip(0, 50) * 0.15
        + df["ev_ecart_moy"].clip(-3, 3) * 3 * 0.20
        + (5 - df["ev_note_n1_moy"].clip(1, 5)) * 3 * 0.20
    ).clip(0, 100)

    df["feat_desengagement"] = (
        (10 - df["form_nb"].clip(0, 10)) * 0.3
        + (10 - df["mis_nb"].clip(0, 10)) * 0.2
        + df["cg_solde_min"].clip(0, 100).apply(lambda x: max(0, 30 - x)) * 0.3
        + df["form_absent"].clip(0, 5) * 0.2
    ).clip(0, 100)

    df["feat_instabilite"] = (df["mob_nb"].fillna(0) * 0.5 + df["ab_pct_irr"].fillna(0) * 10 * 0.5).clip(0, 100)

    df["feat_degradation"] = (
        df["ab_pente_temporelle"].clip(-5, 30).apply(lambda x: max(0, x)) * 0.35
        + df["ev_pente_note"].clip(-3, 3).apply(lambda x: max(0, -x)) * 10 * 0.35
        + df["cg_pente_solde"].clip(-20, 20).apply(lambda x: max(0, -x)) * 0.30
    ).round(3)

    df["feat_flag_cert_psy"] = (df["ab_nb_cert_psy"] > 0).astype(int)
    df["feat_flag_retard"] = (df["ab_nb_retards"] >= 5).astype(int)
    df["feat_surestimation"] = (df["ev_ecart_moy"] > 1.0).astype(int)
    df["feat_engagement_idx"] = (
        df["form_nb"].clip(0, 10) * 0.4 + df["mis_nb"].clip(0, 10) * 0.3 + df["mob_nb"].clip(0, 5) * 0.3
    ).round(3)

    df["feat_age_entree"] = df["age"] - df["anciennete_ans"]
    df["feat_junior_instable"] = ((df["anciennete_ans"] <= 3) & (df["mob_nb"] >= 1)).astype(int)

    df["feat_salaire_par_anc"] = (df["salaire_brut_mad"] / df["anciennete_ans"].clip(lower=0.5)).clip(0, 100_000)

    # Tranches
    df["classe_salaire"] = pd.cut(
        df["salaire_brut_mad"],
        bins=[0, 9000, 14000, 22000, 35000, 999999],
        labels=["<9K", "9-14K", "14-22K", "22-35K", ">35K"],
    ).astype(str)
    df["tranche_anc"] = pd.cut(
        df["anciennete_ans"],
        bins=[-0.1, 2, 5, 10, 20, 100],
        labels=["<2ans", "2-5ans", "5-10ans", "10-20ans", ">20ans"],
    ).astype(str)
    df["tranche_age"] = pd.cut(
        pd.to_numeric(df.get("age", pd.Series([35] * len(df))), errors="coerce"),
        bins=[0, 30, 40, 50, 100],
        labels=["<30", "30-40", "40-50", ">50"],
    ).astype(str)

    return df


def preprocess(df: pd.DataFrame, fit: bool = True, artifacts: dict = None):
    """
    Prépare les features pour l'entraînement ou l'inférence.
    Compatible avec les artefacts Colab.
    """
    # Extraire les cibles AVANT de dropper
    y_att = df["attrition"].astype(int) if "attrition" in df.columns else None
    y_psy = df["attrition_psy"].astype(int) if "attrition_psy" in df.columns else None

    df = build_features(df)

    # Drop colonnes inutiles (en minuscules d'origine)
    drop = [c for c in DROP_COLS if c in df.columns]
    df = df.drop(columns=drop)

    # Identifier numériques et catégorielles pour imputation
    # Utilisation de select_dtypes pour éviter de traiter des colonnes string comme numériques
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    # Exclure les cibles
    num_cols = [c for c in num_cols if c not in ["attrition", "attrition_psy"]]
    cat_cols = [c for c in df.columns if c not in num_cols and c not in ["attrition", "attrition_psy"]]

    print(f"DEBUG: num_cols={num_cols}")
    print(f"DEBUG: cat_cols={cat_cols}")
    print(f"DEBUG: dtypes=\n{df.dtypes}")

    # S'assurer que les colonnes catégorielles sont de type string
    for c in cat_cols:
        df[c] = df[c].astype(str)

    if fit:
        artifacts = {}
        # Imputation
        imp_num = SimpleImputer(strategy="median")
        imp_cat = SimpleImputer(strategy="most_frequent")

        if num_cols:
            df[num_cols] = imp_num.fit_transform(df[num_cols])
        if cat_cols:
            df[cat_cols] = imp_cat.fit_transform(df[cat_cols])

        artifacts["imputer_num"] = imp_num
        artifacts["imputer_cat"] = imp_cat

        # Label encoding
        label_encs = {}
        for col in LABEL_COLS:
            if col in df.columns:
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col])
                label_encs[col] = le
        artifacts["label_encoders"] = label_encs

        # One Hot Encoding
        df = pd.get_dummies(df, columns=[c for c in OHE_COLS if c in df.columns])

        # Clean column names
        df.columns = [re.sub(r"[^A-Za-z0-9_]", "_", c) for c in df.columns]

        # Scaling
        scaler = StandardScaler()
        # Scale uniquement les colonnes numériques qui ne sont pas des flags
        # Filtrer par dtype pour éviter d'inclure des colonnes string qui n'auraient pas été encodées
        scale_cols = [
            c
            for c in df.columns
            if df[c].dtype in [np.float64, np.float32, np.int64, np.int32]
            and not c.startswith("FEAT_flag")
            and not c.startswith("FEAT_mauvaise_eval")
            and not c.startswith("FEAT_baisse_perf")
            and not c.startswith("FEAT_absenteisme_chronique")
            and not c.startswith("FEAT_junior_instable")
            and not c.startswith("FEAT_surestimation")
        ]
        if scale_cols:
            df[scale_cols] = scaler.fit_transform(df[scale_cols])
        artifacts["scaler_attrition"] = scaler  # on utilise le meme pour psy ici
        artifacts["scaler_psy"] = scaler
        artifacts["scale_cols"] = scale_cols
        artifacts["feature_names"] = df.columns.tolist()

        # Filtrer pour garder seulement les colonnes numériques (y inclus les dummies)
        numeric_cols = df.select_dtypes(include=[np.number, np.bool_]).columns.tolist()
        if numeric_cols != df.columns.tolist():
            non_numeric = [c for c in df.columns if c not in numeric_cols]
            log.warning(f"Dropping non-numeric columns: {non_numeric}")
            df = df[numeric_cols]
        artifacts["feature_names"] = df.columns.tolist()

    else:
        assert artifacts is not None, "artifacts requis pour inférence"
        imp_num = artifacts.get("imputer_num", artifacts.get("imp_num"))
        imp_cat = artifacts.get("imputer_cat", artifacts.get("imp_cat"))

        if imp_num and hasattr(imp_num, "feature_names_in_"):
            num_cols_colab = list(imp_num.feature_names_in_)
            for c in num_cols_colab:
                if c not in df.columns:
                    df[c] = np.nan
            df[num_cols_colab] = imp_num.transform(df[num_cols_colab])

        if imp_cat and hasattr(imp_cat, "feature_names_in_"):
            cat_cols_colab = list(imp_cat.feature_names_in_)
            for c in cat_cols_colab:
                if c not in df.columns:
                    df[c] = "Unknown"
                df[c] = df[c].astype(str)
            df[cat_cols_colab] = imp_cat.transform(df[cat_cols_colab])

        label_encs = artifacts.get("label_encoders", artifacts.get("label_encs", {}))
        for col, le in label_encs.items():
            if col in df.columns:
                known_classes = set(le.classes_)
                df[col] = (
                    df[col]
                    .astype(str)
                    .map(
                        lambda s: (
                            s
                            if s in known_classes
                            else ("<unknown>" if "<unknown>" in known_classes else le.classes_[0])
                        )
                    )
                )
                df[col] = le.transform(df[col])

        df = pd.get_dummies(df, columns=[c for c in OHE_COLS if c in df.columns])
        df.columns = [re.sub(r"[^A-Za-z0-9_]", "_", c) for c in df.columns]

        feat_names = artifacts.get("feature_names", [])
        if not feat_names:
            scaler = artifacts.get("scaler_attrition", artifacts.get("scaler"))
            if hasattr(scaler, "feature_names_in_"):
                feat_names = list(scaler.feature_names_in_)

        for c in feat_names:
            if c not in df.columns:
                df[c] = 0
        df = df[feat_names]

        scaler = artifacts.get("scaler_attrition", artifacts.get("scaler"))
        scale_cols = artifacts.get("scale_cols")
        if not scale_cols and hasattr(scaler, "feature_names_in_"):
            scale_cols = list(scaler.feature_names_in_)

        if scale_cols:
            df[scale_cols] = scaler.transform(df[scale_cols])

        # Ensure only numeric columns (include uint8 and bool for dummy variables)
        numeric_cols = df.select_dtypes(include=[np.number, np.bool_]).columns.tolist()
        if numeric_cols != df.columns.tolist():
            dropped = [c for c in df.columns if c not in numeric_cols]
            log.warning(f"[Inference] Dropping non-numeric columns: {dropped}")
            df = df[numeric_cols]

    return df, y_att, y_psy, artifacts
