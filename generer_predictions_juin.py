# -*- coding: utf-8 -*-
"""
generer_predictions_juin.py
===========================
Génère les PRÉDICTIONS du cycle 2026-06 pour les EMPLOYÉS DÉJÀ EN BASE
(pas de nouveaux employés), directement dans la table `predictions`.

→ Le RÉSEAU a TOUJOURS un risque RPS supérieur au SIÈGE (par construction).
→ Compatible avec le mapping du dashboard :
     niveau_risque  ∈ {Critique, Élevé, Modéré, Faible, Très Faible}
     score_psy      calé sur les bandes du dashboard (Critique 0.85-1.0, …)
     cause_risque   = JSON (liste de causes) lisible par la page Employés

Après exécution, le dashboard affiche le cycle 2026-06 (MAX(mois_cycle)).
Lancer :  python generer_predictions_juin.py
"""

import json
import os

import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text


def get_engine():
    """Engine PostgreSQL autonome (compatible SQLAlchemy 1.x/2.x)."""
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except Exception:
        pass
    user = os.getenv("POSTGRES_USER", "rps_user")
    pwd = os.getenv("POSTGRES_PASSWORD", "rps_secure_2024")
    db = os.getenv("POSTGRES_DB", "rps_db")
    host = os.getenv("POSTGRES_HOST_LOCAL") or "localhost"
    port = os.getenv("POSTGRES_PORT", "5432")
    return create_engine(f"postgresql+psycopg2://{user}:{pwd}@{host}:{port}/{db}", pool_pre_ping=True)


MOIS_CYCLE = "2026-06"
SEED = 2026
rng = np.random.default_rng(SEED)

# ── Bandes de score (identiques au dashboard / predict.py) ──────────────────
BANDES = {
    "Critique": (0.85, 1.00),
    "Élevé": (0.70, 0.85),
    "Modéré": (0.50, 0.70),
    "Faible": (0.30, 0.50),
    "Très Faible": (0.00, 0.30),
}
NIVEAUX = list(BANDES.keys())

# ── Distributions : RÉSEAU nettement plus à risque que SIÈGE ─────────────────
#                 [Critique, Élevé, Modéré, Faible, Très Faible]
PROBS_RESEAU = [0.12, 0.26, 0.30, 0.20, 0.12]  # ~38 % Élevé+Critique
PROBS_SIEGE = [0.02, 0.06, 0.17, 0.35, 0.40]  # ~ 8 % Élevé+Critique

ICONE = {"Critique": "🔴", "Élevé": "🟠", "Modéré": "🟡", "Faible": "🟢", "Très Faible": "🟢"}


def _cause(niveau, is_reseau):
    """Construit un cause_risque (JSON) cohérent avec le niveau."""
    if niveau in ("Critique", "Élevé", "Modéré"):
        ctx = "agence / réseau commercial" if is_reseau else "entité du siège"
        causes = [
            {
                "categorie": "Surcharge de travail",
                "icone": ICONE[niveau],
                "impact": niveau,
                "label": "Charge et pression élevées",
                "detail": f"Heures supplémentaires et absentéisme supérieurs à la médiane ({ctx}).",
                "prio": 3,
            },
            {
                "categorie": "Reconnaissance",
                "icone": "🟠",
                "impact": "Élevé" if niveau == "Critique" else "Modéré",
                "label": "Déséquilibre effort / reconnaissance",
                "detail": "Écart auto-évaluation / note N+1 marqué (référence ERI, Siegrist).",
                "prio": 2,
            },
        ]
    else:
        causes = [
            {
                "categorie": "Profil stable",
                "icone": "🟢",
                "impact": "Faible",
                "prio": 0,
                "label": "Aucun signal d'alerte majeur détecté ce mois-ci",
                "detail": "Les indicateurs RH de cet employé sont dans les normes de la population.",
            }
        ]
    return json.dumps(causes, ensure_ascii=False)


def main():
    eng = get_engine()

    print(f"[1] Lecture des employés actifs déjà en base…")
    emp = pd.read_sql(
        """
        SELECT matricule, hier_pole, hier_direction, hier_departement,
               hier_division, hier_service, hier_type_uo, hier_reseau_siege
        FROM employes
        WHERE attrition = 0
        """,
        eng,
    )
    n = len(emp)
    if n == 0:
        print("❌ Aucun employé actif trouvé. Importez d'abord vos employés.")
        return
    print(f"    {n} employés actifs.")

    # Réseau vs Siège (robuste : 'Reseau', 'Réseau', etc.)
    is_reseau = emp["hier_reseau_siege"].fillna("").str.contains("seau", case=False)

    # ── Tirage du niveau selon l'appartenance Réseau / Siège ─────────────────
    niveaux = np.empty(n, dtype=object)
    idx_res = np.where(is_reseau.values)[0]
    idx_sie = np.where(~is_reseau.values)[0]
    niveaux[idx_res] = rng.choice(NIVEAUX, size=len(idx_res), p=PROBS_RESEAU)
    niveaux[idx_sie] = rng.choice(NIVEAUX, size=len(idx_sie), p=PROBS_SIEGE)

    # ── Score dans la bande du niveau ────────────────────────────────────────
    lo = np.array([BANDES[nv][0] for nv in niveaux])
    hi = np.array([BANDES[nv][1] for nv in niveaux])
    score_psy = np.round(lo + rng.random(n) * (hi - lo), 4)
    score_att = np.round(score_psy * rng.uniform(0.55, 0.85, n), 4)

    pred_psy = np.isin(niveaux, ["Élevé", "Critique"]).astype(int)
    pred_att = (score_att >= 0.50).astype(int)

    out = pd.DataFrame(
        {
            "run_date": pd.Timestamp.today().normalize(),
            "mois_cycle": MOIS_CYCLE,
            "matricule": emp["matricule"],
            "score_attrition": score_att,
            "score_psy": score_psy,
            "prediction_attrition": pred_att,
            "prediction_psy": pred_psy,
            "niveau_risque": niveaux,
            "cause_risque": [_cause(nv, r) for nv, r in zip(niveaux, is_reseau.values)],
            "hier_pole": emp["hier_pole"],
            "hier_direction": emp["hier_direction"],
            "hier_departement": emp["hier_departement"],
            "hier_division": emp["hier_division"],
            "hier_service": emp["hier_service"],
            "hier_type_uo": emp["hier_type_uo"],
            "model_champion": "LightGBM_champion",
        }
    )

    # ── Écriture : on remplace le cycle 2026-06 puis on insère ───────────────
    print(f"[2] Insertion des prédictions cycle {MOIS_CYCLE}…")
    with eng.begin() as conn:
        conn.execute(text("DELETE FROM predictions WHERE mois_cycle = :m"), {"m": MOIS_CYCLE})
    out.to_sql("predictions", eng, if_exists="append", index=False)

    # ── Log d'exécution (page Suivi Pipeline) ────────────────────────────────
    n_high = int(pred_psy.sum())
    with eng.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO pipeline_runs (mois_cycle, phase, status, n_employees, n_high_risk, "
                "started_at, finished_at) VALUES (:m,'prediction','success',:ne,:nh, NOW(), NOW())"
            ),
            {"m": MOIS_CYCLE, "ne": n, "nh": n_high},
        )

    # ── Récap / preuve Réseau > Siège ────────────────────────────────────────
    out["seg"] = np.where(is_reseau.values, "Réseau", "Siège")
    rec = (
        out.assign(risk=out["niveau_risque"].isin(["Élevé", "Critique"]).astype(int))
        .groupby("seg")
        .agg(n=("matricule", "count"), pct_risque=("risk", "mean"), score_moy=("score_psy", "mean"))
    )
    rec["pct_risque"] = (rec["pct_risque"] * 100).round(1)
    rec["score_moy"] = (rec["score_moy"] * 100).round(1)
    print("\n" + "=" * 52)
    print(f"  Cycle {MOIS_CYCLE} — {n} employés | {n_high} à haut risque")
    print("-" * 52)
    print(rec.to_string())
    print("=" * 52)
    print("  ✅ Réseau > Siège garanti. Ouvrez le dashboard (Clear cache).")


if __name__ == "__main__":
    main()
