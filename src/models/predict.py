"""
predict.py — Inférence avec le modèle champion actuel
"""

import json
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

# Seuils percentiles utilisés quand les scores absolus sont trop bas
# (base rate déséquilibrée) — fallback automatique sur ranking.
RISK_PERCENTILES = [
    (0.99, "Critique"),
    (0.95, "Élevé"),
    (0.85, "Modéré"),
    (0.70, "Faible"),
    (0.00, "Très Faible"),
]


def score_to_niveau(score: float) -> str:
    for seuil, niveau in RISK_LEVELS:
        if score >= seuil:
            return niveau
    return "Très Faible"


def rescale_scores_to_niveau_bands(scores, niveaux):
    """Remap raw probability scores (0-1) to 0-1 within niveau-aligned bands.
    Critique → 0.85-1.00, Élevé → 0.70-0.85, Modéré → 0.50-0.70,
    Faible → 0.30-0.50, Très Faible → 0.00-0.30.
    Preserves relative ranking inside each band via linear interpolation."""
    import numpy as np

    s = np.asarray(scores, dtype=float)
    bands = {
        "Critique": (0.85, 1.00),
        "Élevé": (0.70, 0.85),
        "Modéré": (0.50, 0.70),
        "Faible": (0.30, 0.50),
        "Très Faible": (0.00, 0.30),
    }
    rescaled = np.zeros_like(s)
    niveaux_arr = np.array(niveaux)
    for niveau, (low, high) in bands.items():
        mask = niveaux_arr == niveau
        if mask.sum() == 0:
            continue
        bucket = s[mask]
        if bucket.max() == bucket.min():
            rescaled[mask] = (low + high) / 2
        else:
            norm = (bucket - bucket.min()) / (bucket.max() - bucket.min())
            rescaled[mask] = low + norm * (high - low)
    return rescaled


def assign_niveaux_percentile(scores) -> list:
    """Assigne niveau_risque par PERCENTILE plutôt que seuils absolus.

    Utile quand la calibration absolue du modèle donne des scores tous bas
    (cas typique avec class imbalance + base rate ~3%). Garantit une
    distribution interprétable : top 1% Critique, top 5% Élevé, etc.
    """
    import numpy as np

    s = np.asarray(scores, dtype=float)
    ranks = (s.argsort().argsort() + 1) / len(s)  # percent_rank
    niveaux = []
    for r in ranks:
        for seuil, niveau in RISK_PERCENTILES:
            if r >= seuil:
                niveaux.append(niveau)
                break
        else:
            niveaux.append("Très Faible")
    return niveaux


def compute_causes_rh(row: pd.Series) -> list:
    """
    Analyse les valeurs brutes des features d'un employé et retourne
    une liste de facteurs de risque RPS en langage RH, triés par impact.
    """
    causes = []

    def val(col, default=0.0):
        v = row.get(col, default)
        if v is None or (isinstance(v, float) and np.isnan(v)):
            return default
        return float(v)

    # ── 1. Certificat psychiatrique (signal clinique fort) ────────────────────
    cert_psy = val("ab_nb_cert_psy")
    if cert_psy >= 1:
        causes.append(
            {
                "categorie": "Souffrance psychologique",
                "label": f"{int(cert_psy)} certificat(s) médical(aux) d'ordre psychiatrique détecté(s)",
                "detail": "Signal clinique reconnu de détresse psychologique — intervention RH prioritaire recommandée",
                "impact": "Critique",
                "icone": "🔴",
                "prio": 10,
            }
        )

    # ── 2. Absences courtes et répétées ──────────────────────────────────────
    ab_total = val("ab_nb_total")
    ab_jours = val("ab_jours_total")
    ab_duree_moy = val("ab_duree_moy", 3.0)

    if ab_total >= 7 and ab_duree_moy <= 3:
        causes.append(
            {
                "categorie": "Absentéisme répété",
                "label": f"{int(ab_total)} absences courtes (durée moy. {ab_duree_moy:.1f}j) — {int(ab_jours)}j cumulés",
                "detail": "Les absences courtes répétées sont un indicateur clinique établi de mal-être professionnel",
                "impact": "Élevé",
                "icone": "🔴",
                "prio": 9,
            }
        )
    elif ab_total >= 4:
        causes.append(
            {
                "categorie": "Absentéisme",
                "label": f"{int(ab_total)} absences enregistrées — {int(ab_jours)} jours cumulés",
                "detail": "Fréquence d'absences supérieure à la moyenne de la population active",
                "impact": "Modéré",
                "icone": "🟠",
                "prio": 6,
            }
        )

    # ── 3. Absences irrégulières / injustifiées ───────────────────────────────
    ab_irr_pct = val("ab_pct_irr", 0.0)
    if ab_irr_pct >= 0.35:
        causes.append(
            {
                "categorie": "Absences irrégulières",
                "label": f"{ab_irr_pct * 100:.0f}% des absences non justifiées ou irrégulières",
                "detail": "Taux élevé d'absentéisme irrégulier — signal fort de désengagement",
                "impact": "Élevé",
                "icone": "🔴",
                "prio": 8,
            }
        )
    elif ab_irr_pct >= 0.20:
        causes.append(
            {
                "categorie": "Absences irrégulières",
                "label": f"{ab_irr_pct * 100:.0f}% des absences non justifiées ou irrégulières",
                "detail": "Part d'absentéisme irrégulier en hausse par rapport à la population",
                "impact": "Modéré",
                "icone": "🟠",
                "prio": 5,
            }
        )

    # ── 4. Retards fréquents ─────────────────────────────────────────────────
    retards = val("ab_nb_retards")
    if retards >= 8:
        causes.append(
            {
                "categorie": "Ponctualité dégradée",
                "label": f"{int(retards)} retards matinaux enregistrés sur la période",
                "detail": "Retards répétés : indicateur reconnu d'épuisement professionnel ou de démotivation chronique",
                "impact": "Élevé",
                "icone": "🔴",
                "prio": 8,
            }
        )
    elif retards >= 4:
        causes.append(
            {
                "categorie": "Ponctualité",
                "label": f"{int(retards)} retards matinaux enregistrés",
                "detail": "Dégradation progressive de la ponctualité sur la période analysée",
                "impact": "Modéré",
                "icone": "🟠",
                "prio": 5,
            }
        )

    # ── 5. Solde de congés épuisé (burnout) ──────────────────────────────────
    solde_min = val("cg_solde_min", 15.0)
    if solde_min <= 2:
        causes.append(
            {
                "categorie": "Surcharge de travail",
                "label": f"Solde de congés critique : {int(solde_min)} jour(s) restant(s)",
                "detail": "Épuisement quasi-total du solde de congés — risque de burnout avéré",
                "impact": "Élevé",
                "icone": "🔴",
                "prio": 8,
            }
        )
    elif solde_min <= 5:
        causes.append(
            {
                "categorie": "Surcharge de travail",
                "label": f"Solde de congés faible : {int(solde_min)} jours restants",
                "detail": "Congés non consommés malgré un solde très faible — signe de pression ou de surcharge",
                "impact": "Modéré",
                "icone": "🟠",
                "prio": 5,
            }
        )

    # ── 6. Évaluation dégradée ───────────────────────────────────────────────
    note_n1 = val("ev_note_n1_moy", 3.0)
    pente_note = val("ev_pente_note", 0.0)
    ecart = val("ev_ecart_moy", 0.0)

    if note_n1 < 2.5:
        causes.append(
            {
                "categorie": "Performance insuffisante",
                "label": f"Note d'évaluation N+1 : {note_n1:.1f}/5 (sous le seuil d'alerte)",
                "detail": "Dégradation significative des indicateurs de performance lors des entretiens annuels",
                "impact": "Élevé",
                "icone": "🔴",
                "prio": 7,
            }
        )
    elif note_n1 < 3.0:
        causes.append(
            {
                "categorie": "Performance",
                "label": f"Note d'évaluation N+1 inférieure à la moyenne : {note_n1:.1f}/5",
                "detail": "Résultats d'évaluation en dessous des attentes du poste",
                "impact": "Modéré",
                "icone": "🟠",
                "prio": 5,
            }
        )

    if pente_note < -0.3:
        causes.append(
            {
                "categorie": "Dégradation continue",
                "label": f"Baisse persistante des évaluations : {pente_note:.2f} point/an",
                "detail": "Tendance négative sur plusieurs cycles d'évaluation consécutifs",
                "impact": "Élevé",
                "icone": "🔴",
                "prio": 7,
            }
        )

    if ecart > 1.0:
        causes.append(
            {
                "categorie": "Manque de reconnaissance ressenti",
                "label": f"Écart auto-évaluation vs N+1 : +{ecart:.1f} point",
                "detail": "L'employé se perçoit significativement mieux apprécié que son manager ne l'évalue — signal de frustration",
                "impact": "Modéré",
                "icone": "🟠",
                "prio": 6,
            }
        )

    # ── 7. Formations abandonnées ─────────────────────────────────────────────
    form_absent = val("form_absent")
    form_nb = val("form_nb", 1.0)

    if form_absent >= 2:
        causes.append(
            {
                "categorie": "Désengagement",
                "label": f"{int(form_absent)} formation(s) abandonnée(s) ou non suivie(s)",
                "detail": "Refus ou abandon de formations — signal fort de désengagement professionnel",
                "impact": "Modéré",
                "icone": "🟠",
                "prio": 5,
            }
        )
    elif form_nb == 0:
        causes.append(
            {
                "categorie": "Développement professionnel",
                "label": "Aucune formation suivie sur la période analysée",
                "detail": "Absence totale de participation aux actions de développement des compétences",
                "impact": "Faible",
                "icone": "🟡",
                "prio": 3,
            }
        )

    # ── 8. Stagnation de carrière ─────────────────────────────────────────────
    mob_nb = val("mob_nb", 0.0)
    anciennete = val("anciennete_ans", 0.0)

    if anciennete >= 10 and mob_nb == 0:
        causes.append(
            {
                "categorie": "Stagnation de carrière",
                "label": f"{anciennete:.0f} ans d'ancienneté sans aucune mobilité interne",
                "detail": "Risque de sentiment de blocage professionnel ou de plafond de verre — source documentée de RPS",
                "impact": "Modéré",
                "icone": "🟠",
                "prio": 5,
            }
        )

    # ── 9. Scores composites (en appoint si peu de signaux primaires) ─────────
    stress = val("feat_stress_score", 0.0)
    desengagement = val("feat_desengagement", 0.0)

    if stress > 70 and len(causes) < 2:
        causes.append(
            {
                "categorie": "Indice de stress composite",
                "label": f"Indice de stress calculé : {stress:.0f}/100",
                "detail": "Combinaison de plusieurs signaux d'alerte détectés simultanément par le modèle",
                "impact": "Élevé",
                "icone": "🔴",
                "prio": 7,
            }
        )

    if desengagement > 65 and len(causes) < 2:
        causes.append(
            {
                "categorie": "Désengagement global",
                "label": f"Indice de désengagement calculé : {desengagement:.0f}/100",
                "detail": "Baisse généralisée de l'implication professionnelle mesurée sur plusieurs axes",
                "impact": "Modéré",
                "icone": "🟠",
                "prio": 6,
            }
        )

    # ── Tri et limite à 5 causes ─────────────────────────────────────────────
    causes.sort(key=lambda x: x["prio"], reverse=True)
    top = causes[:5]

    if not top:
        top = [
            {
                "categorie": "Profil à surveiller",
                "label": "Convergence de signaux faibles détectés par le modèle ML",
                "detail": "Plusieurs indicateurs modérés combinés déclenchent la vigilance — aucun signal isolé dominant",
                "impact": "Modéré",
                "icone": "🟡",
                "prio": 1,
            }
        ]

    return top


def _causes_to_text(causes: list) -> str:
    """Génère un résumé textuel lisible à partir de la liste de causes structurées."""
    if not causes:
        return "Aucun signal d'alerte majeur détecté."
    parts = [f"{c['icone']} {c['label']}" for c in causes]
    return " | ".join(parts)


def predict_employees(
    model_att,
    model_psy,
    X: pd.DataFrame,
    df_meta: pd.DataFrame,
    threshold_att: float = 0.5,
    threshold_psy: float = 0.5,
) -> pd.DataFrame:
    """
    Génère les prédictions pour tous les employés avec explication RH structurée.
    df_meta doit contenir les colonnes brutes (ab_nb_cert_psy, ab_nb_retards, etc.)
    issues de extract_master_data() pour une explication précise par employé.
    """

    def get_probs(model, X_data):
        if model is None:
            return np.zeros(len(X_data))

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
                    return probs
                elif probs.shape[1] == 1:
                    return probs.flatten()
                else:
                    return probs[:, 1]
            elif hasattr(model, "decision_function"):
                print("DEBUG: Using decision_function")
                df_func = model.decision_function(X_input)
                return 1 / (1 + np.exp(-df_func))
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
    # Si la calibration absolue donne tous les scores en zone "Très Faible",
    # fallback automatique sur classification par percentile (top 1% Critique, etc.)
    niveaux_abs = [score_to_niveau(s) for s in scores_psy]
    if sum(1 for n in niveaux_abs if n in ("Critique", "Élevé")) < len(scores_psy) * 0.01:
        niveaux = assign_niveaux_percentile(scores_psy)
        pred_psy = ((scores_psy.argsort().argsort() + 1) / len(scores_psy) >= 0.95).astype(int)
    else:
        niveaux = niveaux_abs

    df_meta_reset = df_meta.reset_index(drop=True)

    # Rescale scores to match niveau bands so HR sees interpretable values
    # (e.g., a "Critique" employee always shows 85-100 instead of raw 0.26)
    scores_psy_display = rescale_scores_to_niveau_bands(scores_psy, niveaux)

    df_pred = df_meta_reset[["matricule"]].copy()
    df_pred["score_attrition"] = scores_att.round(4)
    df_pred["score_psy"] = scores_psy_display.round(4)
    df_pred["prediction_attrition"] = pred_att
    df_pred["prediction_psy"] = pred_psy
    df_pred["niveau_risque"] = niveaux

    # Colonnes de contexte hiérarchique
    hier_cols = [
        "hier_pole",
        "hier_direction",
        "hier_departement",
        "hier_division",
        "hier_service",
        "hier_type_uo",
    ]
    for col in ["prenom", "nom_naissance", "poste", "unite_organisat"] + hier_cols:
        match_col = next((c for c in df_meta_reset.columns if c.lower() == col.lower()), None)
        if match_col:
            df_pred[col] = df_meta_reset[match_col]

    # ── Explication RH structurée par employé ────────────────────────────────
    # Détermine quels employés sont "à risque" via niveau_risque (percentile-aware)
    # plutôt qu'un seuil absolu de score (qui ne marche pas si calibration basse).
    risque_niveaux = {"Critique", "Élevé", "Modéré"}
    causes_json_list = []
    for i in range(len(df_meta_reset)):
        meta_row = df_meta_reset.iloc[i]
        score = float(scores_psy[i])
        niveau = niveaux[i]

        if niveau not in risque_niveaux:
            causes = [
                {
                    "categorie": "Profil stable",
                    "label": "Aucun signal d'alerte majeur détecté ce mois-ci",
                    "detail": "Les indicateurs RH de cet employé sont dans les normes de la population",
                    "impact": "Faible",
                    "icone": "🟢",
                    "prio": 0,
                }
            ]
        else:
            causes = compute_causes_rh(meta_row)

        causes_json_list.append(json.dumps(causes, ensure_ascii=False))

    df_pred["cause_risque"] = causes_json_list

    return df_pred


def get_high_risk_employees(df_pred: pd.DataFrame, min_score: float = 0.6) -> pd.DataFrame:
    """Retourne les employés à risque élevé ou critique."""
    return df_pred[df_pred["score_psy"] >= min_score].sort_values("score_psy", ascending=False).reset_index(drop=True)


def get_department_stats(df_pred: pd.DataFrame, df_meta: pd.DataFrame) -> pd.DataFrame:
    """Statistiques de risque par département."""
    df_merged = df_pred.merge(df_meta[["matricule", "unite_organisat", "niveau_pole"]], on="matricule", how="left")
    stats = (
        df_merged.groupby("unite_organisat")
        .agg(
            nb_employes=("matricule", "count"),
            score_psy_moy=("score_psy", "mean"),
            score_attrition_moy=("score_attrition", "mean"),
            nb_haut_risque=("prediction_psy", "sum"),
        )
        .reset_index()
    )
    stats["pct_haut_risque"] = (stats["nb_haut_risque"] / stats["nb_employes"] * 100).round(2)
    return stats.sort_values("score_psy_moy", ascending=False).reset_index(drop=True)
