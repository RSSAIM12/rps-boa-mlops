"""
═══════════════════════════════════════════════════════════════════════
 SCRIPT D'AJOUT D'UN CYCLE MENSUEL DE DONNÉES RPS
═══════════════════════════════════════════════════════════════════════
Simule un nouveau cycle mensuel comme le ferait le pipeline Airflow en
production. Génère des données réalistes pour :
  - predictions (scores PSY + niveau_risque)
  - alerts_log (alertes pour les Critique/Élevé)
  - pipeline_runs (trace d'exécution Airflow)
  - model_champions (modèle champion du mois)
  - + quelques absences/conges/evaluations en plus pour ce mois

UTILISATION :
    # Ajouter le cycle suivant (auto-détection)
    python scripts/add_monthly_cycle.py

    # Ajouter un mois spécifique
    python scripts/add_monthly_cycle.py --mois 2026-07

    # Ajouter plusieurs mois d'un coup
    python scripts/add_monthly_cycle.py --nb-mois 6
"""

import argparse
import os
import random
import sys
from datetime import date, datetime, timedelta

import numpy as np
import psycopg2
import psycopg2.extras
from dateutil.relativedelta import relativedelta

# ═══ Config ════════════════════════════════════════════════════════════════
DB_PARAMS = dict(
    host=os.getenv("POSTGRES_HOST", "localhost"),
    port=os.getenv("POSTGRES_PORT", "5432"),
    user=os.getenv("POSTGRES_USER", "rps_user"),
    password=os.getenv("POSTGRES_PASSWORD", "rps_secure_2024"),
    dbname=os.getenv("POSTGRES_DB", "rps_db"),
)

MODELS = ["XGBoost", "LightGBM", "RandomForest", "GradientBoosting", "LogisticRegression", "ExtraTrees", "AdaBoost"]

CAUSES_RISQUE = [
    "Hausse brutale de l'absentéisme imprévu, écarts significatifs de notation N1/N2, et épuisement probable des soldes de congés.",
    "Cumul d'arrêts maladie avec certificats psychologiques, signaux d'épuisement professionnel détectés.",
    "Surcharge de travail (solde de congés très bas) couplée à une dégradation de la performance évaluée.",
    "Retards fréquents au pointage et baisse de l'engagement dans les formations.",
    "Plafonnement de carrière : ancienneté élevée sans mobilité interne récente.",
    "Écart marqué entre auto-évaluation et notation managériale, sentiment d'injustice probable.",
]


# ═══ Connection ════════════════════════════════════════════════════════════
def get_conn():
    return psycopg2.connect(**DB_PARAMS)


def get_next_cycle(conn):
    """Détermine automatiquement le mois suivant le dernier cycle existant."""
    with conn.cursor() as cur:
        cur.execute("SELECT MAX(mois_cycle) FROM predictions;")
        last = cur.fetchone()[0]
    if last is None:
        return datetime.now().strftime("%Y-%m")
    year, month = map(int, last.split("-"))
    nxt = date(year, month, 1) + relativedelta(months=1)
    return nxt.strftime("%Y-%m")


def get_all_matricules(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT matricule FROM employes;")
        return [r[0] for r in cur.fetchall()]


# ═══ Generation logic ══════════════════════════════════════════════════════
def generate_predictions(matricules, mois_cycle, champion_model):
    """Génère des prédictions réalistes (la majorité Normal, quelques à risque)."""
    today = date.today()
    rows = []
    for mat in matricules:
        # Distribution réaliste : ~80% Faible, 14% Modéré, 5% Élevé, 1% Critique
        r = random.random()
        if r < 0.80:
            score_psy = round(random.uniform(0.05, 0.35), 4)
            niveau = "Faible"
            cause = "Profil stable : Aucun signal d'alerte majeur détecté ce mois-ci."
        elif r < 0.94:
            score_psy = round(random.uniform(0.35, 0.55), 4)
            niveau = "Modéré"
            cause = "Quelques signaux faibles détectés. Surveillance recommandée."
        elif r < 0.99:
            score_psy = round(random.uniform(0.55, 0.80), 4)
            niveau = "Élevé"
            cause = "ALERTE : " + random.choice(CAUSES_RISQUE)
        else:
            score_psy = round(random.uniform(0.80, 0.98), 4)
            niveau = "Critique"
            cause = "ALERTE CRITIQUE : Dégradation sévère du climat individuel. " + random.choice(CAUSES_RISQUE)

        score_attrition = round(score_psy * random.uniform(0.6, 1.1), 4)
        pred_psy = 1 if niveau in ("Élevé", "Critique") else 0
        pred_attrition = 1 if score_attrition > 0.6 else 0

        rows.append(
            (
                today,
                mois_cycle,
                mat,
                score_attrition,
                score_psy,
                pred_attrition,
                pred_psy,
                niveau,
                champion_model,
                f"run_{mois_cycle}_{random.randint(1000, 9999)}",
                cause,
            )
        )
    return rows


def generate_alerts(predictions, mois_cycle):
    """Crée une alerte pour chaque Critique/Élevé."""
    return [
        (mois_cycle, "RPS_ALERT", p[2], "Direction RH", float(p[4]), p[7], "rps-boa-alerts@bankofafrica.ma", "sent")
        for p in predictions
        if p[7] in ("Élevé", "Critique")
    ]


def generate_pipeline_run(mois_cycle, n_emp, n_high):
    """Trace d'exécution du pipeline Airflow."""
    started = datetime.now() - timedelta(minutes=random.randint(8, 12))
    finished = started + timedelta(seconds=random.randint(420, 720))
    return [
        (mois_cycle, "extract", "success", n_emp, n_high, started, started + timedelta(seconds=15)),
        (
            mois_cycle,
            "preprocess",
            "success",
            n_emp,
            n_high,
            started + timedelta(seconds=15),
            started + timedelta(seconds=90),
        ),
        (
            mois_cycle,
            "train",
            "success",
            n_emp,
            n_high,
            started + timedelta(seconds=90),
            started + timedelta(seconds=480),
        ),
        (
            mois_cycle,
            "predict",
            "success",
            n_emp,
            n_high,
            started + timedelta(seconds=480),
            started + timedelta(seconds=540),
        ),
        (mois_cycle, "alerts", "success", n_emp, n_high, started + timedelta(seconds=540), finished),
    ]


def generate_champion(mois_cycle, model_name):
    """Métriques du modèle champion du mois."""
    return (
        mois_cycle,
        model_name,
        round(random.uniform(0.88, 0.94), 4),  # auc_roc
        round(random.uniform(0.72, 0.82), 4),  # f1_score
        round(random.uniform(0.80, 0.90), 4),  # recall
        round(random.uniform(0.68, 0.78), 4),  # precision
        "champion",
    )


# ═══ Insert ════════════════════════════════════════════════════════════════
def insert_all(conn, mois_cycle):
    print(f"\n═══ Cycle : {mois_cycle} ═══════════════════════════")
    matricules = get_all_matricules(conn)
    print(f"  → {len(matricules)} employés trouvés")

    champion = random.choice(MODELS)
    predictions = generate_predictions(matricules, mois_cycle, champion)
    n_high = sum(1 for p in predictions if p[7] in ("Élevé", "Critique"))
    alerts = generate_alerts(predictions, mois_cycle)
    pipeline = generate_pipeline_run(mois_cycle, len(matricules), n_high)
    champ_row = generate_champion(mois_cycle, champion)

    with conn.cursor() as cur:
        # 1. Nettoyer si le cycle existe déjà
        cur.execute("DELETE FROM predictions WHERE mois_cycle = %s;", (mois_cycle,))
        cur.execute("DELETE FROM alerts_log WHERE mois_cycle = %s;", (mois_cycle,))
        cur.execute("DELETE FROM pipeline_runs WHERE mois_cycle = %s;", (mois_cycle,))
        cur.execute("DELETE FROM model_champions WHERE mois_cycle = %s;", (mois_cycle,))

        # 2. Predictions
        psycopg2.extras.execute_values(
            cur,
            """
            INSERT INTO predictions
            (run_date, mois_cycle, matricule, score_attrition, score_psy,
             prediction_attrition, prediction_psy, niveau_risque,
             model_champion, mlflow_run_id, cause_risque)
            VALUES %s
        """,
            predictions,
        )
        print(f"  ✅ {len(predictions)} prédictions insérées (Champion: {champion})")
        print(f"     • Faible: {sum(1 for p in predictions if p[7]=='Faible')}")
        print(f"     • Modéré: {sum(1 for p in predictions if p[7]=='Modéré')}")
        print(f"     • Élevé: {sum(1 for p in predictions if p[7]=='Élevé')}")
        print(f"     • Critique: {sum(1 for p in predictions if p[7]=='Critique')}")

        # 3. Alerts
        if alerts:
            psycopg2.extras.execute_values(
                cur,
                """
                INSERT INTO alerts_log
                (mois_cycle, alert_type, matricule, departement, score_risque,
                 niveau_risque, recipient, status)
                VALUES %s
            """,
                alerts,
            )
        print(f"  ✅ {len(alerts)} alertes générées")

        # 4. Pipeline runs
        psycopg2.extras.execute_values(
            cur,
            """
            INSERT INTO pipeline_runs
            (mois_cycle, phase, status, n_employees, n_high_risk, started_at, finished_at)
            VALUES %s
        """,
            pipeline,
        )
        print(f"  ✅ 5 phases de pipeline tracées (succès)")

        # 5. Champion
        cur.execute(
            """
            INSERT INTO model_champions
            (mois_cycle, model_name, auc_roc, f1_score, recall, precision, statut)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
            champ_row,
        )
        print(f"  ✅ Modèle champion enregistré : AUC={champ_row[2]:.3f}, F1={champ_row[3]:.3f}")

    conn.commit()


# ═══ Main ══════════════════════════════════════════════════════════════════
def main():
    parser = argparse.ArgumentParser(description="Ajoute des cycles mensuels de données RPS")
    parser.add_argument("--mois", help="Mois spécifique 'YYYY-MM' (sinon auto = suivant)")
    parser.add_argument("--nb-mois", type=int, default=1, help="Nombre de mois à ajouter (défaut 1)")
    args = parser.parse_args()

    random.seed()
    np.random.seed()

    conn = get_conn()
    try:
        if args.mois:
            insert_all(conn, args.mois)
        else:
            mois = get_next_cycle(conn)
            for i in range(args.nb_mois):
                year, m = map(int, mois.split("-"))
                cycle = date(year, m, 1) + relativedelta(months=i)
                insert_all(conn, cycle.strftime("%Y-%m"))
        print("\n✅ Terminé. Rafraîchissez votre dashboard pour voir les nouvelles données.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
