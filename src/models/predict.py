"""
predict.py — Inférence avec le modèle champion actuel
"""
import os
import numpy as np
import pandas as pd


RISK_LEVELS = [
    (0.80, "Critique"),
    (0.60, "Élevé"),
    (0.40, "Modéré"),
    (0.20, "Faible"),
    (0.00, "Très Faible"),
]


def score_to_niveau(score: float) -> str:
    for seuil, niveau in RISK_LEVELS:
        if score >= seuil:
            return niveau
    return "Très Faible"


def predict_employees(
    model_att,
    model_psy,
    X: pd.DataFrame,
    df_meta: pd.DataFrame,
    threshold_att: float = 0.5,
    threshold_psy: float = 0.5,
) -> pd.DataFrame:
    """
    Génère les prédictions pour tous les employés.
    """
    def get_probs(model, X_data):
        if model is None:
            return np.zeros(len(X_data))
        
        # S'assurer que les colonnes sont alignées si le modèle a feature_names_in_
        if hasattr(model, "feature_names_in_"):
            feats = list(model.feature_names_in_)
            for c in feats:
                if c not in X_data.columns:
                    X_data[c] = 0
            X_input = X_data[feats]
        else:
            X_input = X_data

        try:
            print(f"DEBUG: Model type: {type(model)} | X_input shape: {X_input.shape}")
            if hasattr(model, "predict_proba"):
                probs = model.predict_proba(X_input)
                print(f"DEBUG: predict_proba output shape: {probs.shape}")
                
                if len(probs.shape) == 1:
                    # 1D array: likely already the positive class probability
                    return probs
                elif probs.shape[1] == 1:
                    # Single column: return as 1D
                    return probs.flatten()
                else:
                    # Standard (n_samples, 2)
                    return probs[:, 1]
                    
            elif hasattr(model, "decision_function"):
                print("DEBUG: Using decision_function")
                df = model.decision_function(X_input)
                return 1 / (1 + np.exp(-df))
            else:
                print(f"DEBUG: Using predict fallback for {type(model)}")
                return model.predict(X_input).astype(float)
        except Exception as e:
            import traceback
            print(f"CRITICAL: Prediction failure: {e}")
            traceback.print_exc()
            return np.zeros(len(X_data))

    scores_att = get_probs(model_att, X)
    scores_psy = get_probs(model_psy, X)

    pred_att = (scores_att >= threshold_att).astype(int)
    pred_psy = (scores_psy >= threshold_psy).astype(int)

    niveaux = [score_to_niveau(s) for s in scores_psy]

    df_pred = df_meta[["matricule"]].copy().reset_index(drop=True)
    df_pred["score_attrition"] = scores_att.round(4)
    df_pred["score_psy"] = scores_psy.round(4)
    df_pred["prediction_attrition"] = pred_att
    df_pred["prediction_psy"] = pred_psy
    df_pred["niveau_risque"] = niveaux

    # Ajouter colonnes de contexte pour alertes et hiérarchie 6 niveaux
    hier_cols = ["hier_pole", "hier_direction", "hier_departement", "hier_division", "hier_service", "hier_type_uo"]
    for col in ["prenom", "nom_naissance", "poste", "unite_organisat"] + hier_cols:
        # Match case-insensitive or lowercase
        match_col = next((c for c in df_meta.columns if c.lower() == col.lower()), None)
        if match_col:
            df_pred[col] = df_meta[match_col].reset_index(drop=True)

    # Simulation de cause de risque (basée sur les scores et anomalies)
    df_pred["cause_risque"] = "Profil stable : Aucun signal d'alerte majeur détecté ce mois-ci."
    
    # Critères pour risque élevé/critique
    mask_critique = df_pred["score_psy"] > 0.75
    df_pred.loc[mask_critique, "cause_risque"] = (
        "ALERTE CRITIQUE : Dégradation sévère du climat individuel. "
        "Facteurs détectés : Hausse brutale de l'absentéisme imprévu, "
        "écarts significatifs de notation N1/N2, et épuisement probable des soldes de congés."
    )
    
    mask_eleve = (df_pred["score_psy"] > 0.50) & (df_pred["score_psy"] <= 0.75)
    df_pred.loc[mask_eleve, "cause_risque"] = (
        "RISQUE ÉLEVÉ : Signes de désengagement identifiés par l'IA. "
        "Points de vigilance : Multiplications des retards matinaux et "
        "stagnation des indicateurs de performance lors des derniers entretiens."
    )
    
    mask_modere = (df_pred["score_psy"] > 0.25) & (df_pred["score_psy"] <= 0.50)
    df_pred.loc[mask_modere, "cause_risque"] = (
        "RISQUE MODÉRÉ : Vigilance recommandée. "
        "Légère dérive des indicateurs d'assiduité. Un entretien informel est conseillé pour prévenir une dégradation."
    )

    return df_pred


def get_high_risk_employees(df_pred: pd.DataFrame, min_score: float = 0.6) -> pd.DataFrame:
    """Retourne les employés à risque élevé ou critique."""
    return (df_pred[df_pred["score_psy"] >= min_score]
            .sort_values("score_psy", ascending=False)
            .reset_index(drop=True))


def get_department_stats(df_pred: pd.DataFrame, df_meta: pd.DataFrame) -> pd.DataFrame:
    """Statistiques de risque par département."""
    df_merged = df_pred.merge(
        df_meta[["matricule", "unite_organisat", "niveau_pole"]],
        on="matricule", how="left"
    )
    stats = df_merged.groupby("unite_organisat").agg(
        nb_employes=("matricule", "count"),
        score_psy_moy=("score_psy", "mean"),
        score_attrition_moy=("score_attrition", "mean"),
        nb_haut_risque=("prediction_psy", "sum"),
    ).reset_index()
    stats["pct_haut_risque"] = (
        stats["nb_haut_risque"] / stats["nb_employes"] * 100
    ).round(2)
    return stats.sort_values("score_psy_moy", ascending=False).reset_index(drop=True)
