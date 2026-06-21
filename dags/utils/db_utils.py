"""
db_utils.py — Connexions et requêtes PostgreSQL pour le pipeline RPS BOA
"""

import logging
import os
from datetime import datetime

import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor
from sqlalchemy import create_engine, text

log = logging.getLogger(__name__)


def get_pg_conn():
    """Connexion psycopg2 brute."""
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "postgres"),
        port=int(os.getenv("POSTGRES_PORT", 5432)),
        user=os.getenv("POSTGRES_USER", "rps_user"),
        password=os.getenv("POSTGRES_PASSWORD", "rps_secure_2024"),
        dbname=os.getenv("POSTGRES_DB", "rps_db"),
    )


def get_engine():
    """SQLAlchemy engine pour pandas."""
    user = os.getenv("POSTGRES_USER", "rps_user")
    pw = os.getenv("POSTGRES_PASSWORD", "rps_secure_2024")
    host = os.getenv("POSTGRES_HOST", "postgres")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "rps_db")
    return create_engine(f"postgresql+psycopg2://{user}:{pw}@{host}:{port}/{db}")


def extract_master_data(mois_cycle: str) -> pd.DataFrame:
    """
    Extrait et agrège toutes les tables pour construire la master table.
    mois_cycle : ex '2026-01'
    """
    engine = get_engine()
    query = """
    WITH
    abs_agg AS (
        SELECT
            matricule,
            COUNT(*) AS ab_nb_total,
            SUM(nombre_jours) AS ab_jours_total,
            AVG(nombre_jours) AS ab_duree_moy,
            SUM(retard_matin) AS ab_nb_retards,
            SUM(cert_psy) AS ab_nb_cert_psy,
            SUM(CASE WHEN motif_code='MDP' THEN 1 ELSE 0 END)::FLOAT
                / NULLIF(COUNT(*),0) AS ab_pct_mdp,
            SUM(CASE WHEN motif_code='IRR' THEN 1 ELSE 0 END)::FLOAT
                / NULLIF(COUNT(*),0) AS ab_pct_irr,
            SUM(CASE WHEN motif_code='MAN' THEN 1 ELSE 0 END)::FLOAT
                / NULLIF(COUNT(*),0) AS ab_pct_man,
            SUM(CASE WHEN motif_code='MAI' THEN 1 ELSE 0 END)::FLOAT
                / NULLIF(COUNT(*),0) AS ab_pct_mai,
            SUM(CASE WHEN motif_code='MAT' THEN 1 ELSE 0 END)::FLOAT
                / NULLIF(COUNT(*),0) AS ab_pct_mat,
            -- pente temporelle (régression linéaire simple sur années)
            REGR_SLOPE(nombre_jours::FLOAT, annee::FLOAT) AS ab_pente_temporelle
        FROM absences
        GROUP BY matricule
    ),
    eval_agg AS (
        SELECT
            matricule,
            AVG(auto_evaluation) AS ev_auto_moy,
            AVG(note_n1) AS ev_note_n1_moy,
            AVG(note_n2) AS ev_note_n2_moy,
            AVG(ecart_auto_n1) AS ev_ecart_moy,
            STDDEV(note_n1) AS ev_note_n1_std,
            REGR_SLOPE(note_n1::FLOAT, annee::FLOAT) AS ev_pente_note,
            MAX(note_n1) FILTER (WHERE annee = (SELECT MAX(annee) FROM evaluations)) AS ev_note_last
        FROM evaluations
        GROUP BY matricule
    ),
    cng_agg AS (
        SELECT
            matricule,
            AVG(total_solde) AS cg_solde_moy,
            MIN(total_solde) AS cg_solde_min,
            MAX(total_solde) AS cg_solde_max,
            REGR_SLOPE(total_solde::FLOAT, annee::FLOAT) AS cg_pente_solde
        FROM conges
        GROUP BY matricule
    ),
    form_agg AS (
        SELECT
            matricule,
            COUNT(*) AS form_nb,
            SUM(heures) AS form_heures,
            COUNT(DISTINCT categorie) AS form_categories,
            SUM(CASE WHEN statut='Absent' THEN 1 ELSE 0 END) AS form_absent
        FROM formations
        GROUP BY matricule
    ),
    mis_agg AS (
        SELECT matricule, COUNT(*) AS mis_nb, SUM(montant_total) AS mis_montant
        FROM missions GROUP BY matricule
    ),
    mob_agg AS (
        SELECT matricule, COUNT(*) AS mob_nb FROM mobilites GROUP BY matricule
    )
    SELECT
        e.*,
        COALESCE(a.ab_nb_total,0) AS ab_nb_total,
        COALESCE(a.ab_jours_total,0) AS ab_jours_total,
        COALESCE(a.ab_duree_moy,0) AS ab_duree_moy,
        COALESCE(a.ab_nb_retards,0) AS ab_nb_retards,
        COALESCE(a.ab_nb_cert_psy,0) AS ab_nb_cert_psy,
        COALESCE(a.ab_pct_mdp,0) AS ab_pct_mdp,
        COALESCE(a.ab_pct_irr,0) AS ab_pct_irr,
        COALESCE(a.ab_pct_man,0) AS ab_pct_man,
        COALESCE(a.ab_pct_mai,0) AS ab_pct_mai,
        COALESCE(a.ab_pct_mat,0) AS ab_pct_mat,
        COALESCE(a.ab_pente_temporelle,0) AS ab_pente_temporelle,
        COALESCE(ev.ev_auto_moy,3) AS ev_auto_moy,
        COALESCE(ev.ev_note_n1_moy,3) AS ev_note_n1_moy,
        COALESCE(ev.ev_note_n2_moy,3) AS ev_note_n2_moy,
        COALESCE(ev.ev_ecart_moy,0) AS ev_ecart_moy,
        COALESCE(ev.ev_note_n1_std,0) AS ev_note_n1_std,
        COALESCE(ev.ev_pente_note,0) AS ev_pente_note,
        COALESCE(ev.ev_note_last,3) AS ev_note_last,
        COALESCE(c.cg_solde_moy,20) AS cg_solde_moy,
        COALESCE(c.cg_solde_min,5) AS cg_solde_min,
        COALESCE(c.cg_solde_max,30) AS cg_solde_max,
        COALESCE(c.cg_pente_solde,0) AS cg_pente_solde,
        COALESCE(f.form_nb,0) AS form_nb,
        COALESCE(f.form_heures,0) AS form_heures,
        COALESCE(f.form_categories,0) AS form_categories,
        COALESCE(f.form_absent,0) AS form_absent,
        COALESCE(m.mis_nb,0) AS mis_nb,
        COALESCE(m.mis_montant,0) AS mis_montant,
        COALESCE(mb.mob_nb,0) AS mob_nb
    FROM employes e
    LEFT JOIN abs_agg a ON e.matricule = a.matricule
    LEFT JOIN eval_agg ev ON e.matricule = ev.matricule
    LEFT JOIN cng_agg c ON e.matricule = c.matricule
    LEFT JOIN form_agg f ON e.matricule = f.matricule
    LEFT JOIN mis_agg m ON e.matricule = m.matricule
    LEFT JOIN mob_agg mb ON e.matricule = mb.matricule
    WHERE e.attrition = 0 OR e.annee_depart <= :annee_max
    """
    annee_max = int(mois_cycle[:4])
    # Utilisation de la connexion brute pour éviter les problèmes de compatibilité SQLAlchemy/pandas
    conn = get_pg_conn()
    query_fixed = query.replace(":annee_max", str(annee_max))
    df = pd.read_sql(query_fixed, conn)
    conn.close()
    return df


def save_predictions(df_pred: pd.DataFrame, mois_cycle: str, model_name: str, run_id: str):
    """Sauvegarde les prédictions mensuelles dans PostgreSQL (idempotent)."""
    df_pred = df_pred.copy()
    df_pred["mois_cycle"] = mois_cycle
    df_pred["run_date"] = datetime.now().date()
    df_pred["model_champion"] = model_name
    df_pred["mlflow_run_id"] = run_id
    cols = [
        "run_date",
        "mois_cycle",
        "matricule",
        "score_attrition",
        "score_psy",
        "prediction_attrition",
        "prediction_psy",
        "niveau_risque",
        "cause_risque",
        "hier_pole",
        "hier_direction",
        "hier_departement",
        "hier_division",
        "hier_service",
        "hier_type_uo",
        "model_champion",
        "mlflow_run_id",
    ]

    # Remplacer les NaN par None pour PostgreSQL
    df_pred = df_pred.where(pd.notnull(df_pred), None)

    tuples = [tuple(x) for x in df_pred[cols].to_numpy()]
    insert_query = f"INSERT INTO predictions ({','.join(cols)}) VALUES %s"
    delete_query = "DELETE FROM predictions WHERE mois_cycle = %s"

    conn = get_pg_conn()
    try:
        from psycopg2.extras import execute_values

        with conn.cursor() as cur:
            # Nettoyer les prédictions précédentes du même mois pour éviter les doublons
            cur.execute(delete_query, (mois_cycle,))
            execute_values(cur, insert_query, tuples)
        conn.commit()
    finally:
        conn.close()


def save_champion(champion_info: dict):
    """Enregistre le champion candidat (déployé au prochain cycle)."""
    # Fix défensif : garantir un target non-null (évite des entrées "None" en DB)
    if not champion_info.get("target"):
        # Inférence depuis le nom du modèle ou défaut "Attrition"
        name = (champion_info.get("model_name") or "").lower()
        champion_info["target"] = "Attrition_PSY" if "psy" in name else "Attrition"
        log.warning(
            f"save_champion: target vide → défaut '{champion_info['target']}' "
            f"(model={champion_info.get('model_name')})"
        )

    conn = get_pg_conn()
    try:
        with conn.cursor() as cur:
            # 1. Retirer l'ancien champion candidate pour cette cible
            cur.execute(
                """
                UPDATE model_champions SET statut='retired'
                WHERE target=%s AND statut='champion'
            """,
                (champion_info["target"],),
            )

            # 2. Insérer le nouveau
            cur.execute(
                """
                INSERT INTO model_champions
                  (mois_cycle,model_name,mlflow_run_id,mlflow_model_uri,
                   auc_roc,f1_score,recall,precision,mcc,ks_stat,target,statut)
                VALUES
                  (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """,
                (
                    champion_info["mois_cycle"],
                    champion_info["model_name"],
                    champion_info["mlflow_run_id"],
                    champion_info["mlflow_model_uri"],
                    champion_info["auc_roc"],
                    champion_info["f1_score"],
                    champion_info["recall"],
                    champion_info["precision"],
                    champion_info["mcc"],
                    champion_info["ks_stat"],
                    champion_info["target"],
                    champion_info["statut"],
                ),
            )
        conn.commit()
    finally:
        conn.close()


def get_current_champion(target: str) -> dict:
    """Récupère le champion actuellement en production."""
    conn = get_pg_conn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT * FROM model_champions
                WHERE target=%s AND statut='champion'
                ORDER BY created_at DESC LIMIT 1
            """,
                (target,),
            )
            result = cur.fetchone()
        return dict(result) if result else None
    finally:
        conn.close()


def promote_candidate_to_champion(mois_cycle: str):
    """Promeut le candidat du cycle en champion (début de chaque cycle) et archive l'ancien."""
    conn = get_pg_conn()
    try:
        with conn.cursor() as cur:
            # 1. Archiver l'ancien champion s'il y a un nouveau candidat pour la même target
            cur.execute(
                """
                UPDATE model_champions
                SET statut='archived'
                WHERE statut='champion'
                  AND target IN (
                      SELECT target FROM model_champions
                      WHERE statut='candidate' AND mois_cycle=%s
                  )
            """,
                (mois_cycle,),
            )

            # 2. Promouvoir le candidat du mois
            cur.execute(
                """
                UPDATE model_champions
                SET statut='champion', deployed_at=NOW()
                WHERE statut='candidate' AND mois_cycle=%s
            """,
                (mois_cycle,),
            )
        conn.commit()
    finally:
        conn.close()


def log_pipeline_run(run_metadata: dict):
    """Enregistre les métadonnées d'exécution du pipeline."""
    df = pd.DataFrame([run_metadata])
    df["started_at"] = datetime.now().isoformat()

    # Remplacer les NaN par None
    df = df.where(pd.notnull(df), None)
    cols = list(df.columns)
    tuples = [tuple(x) for x in df[cols].to_numpy()]
    query = f"INSERT INTO pipeline_runs ({','.join(cols)}) VALUES %s"

    conn = get_pg_conn()
    try:
        from psycopg2.extras import execute_values

        with conn.cursor() as cur:
            execute_values(cur, query, tuples)
        conn.commit()
    finally:
        conn.close()


def log_alert(alert: dict):
    """Log une alerte envoyée."""
    df = pd.DataFrame([alert])

    # Remplacer les NaN par None
    df = df.where(pd.notnull(df), None)
    cols = list(df.columns)
    tuples = [tuple(x) for x in df[cols].to_numpy()]
    query = f"INSERT INTO alerts_log ({','.join(cols)}) VALUES %s"

    conn = get_pg_conn()
    try:
        from psycopg2.extras import execute_values

        with conn.cursor() as cur:
            execute_values(cur, query, tuples)
        conn.commit()
    finally:
        conn.close()
