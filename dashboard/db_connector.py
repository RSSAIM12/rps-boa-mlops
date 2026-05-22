import os

import numpy as np
import pandas as pd
import psycopg2
import streamlit as st


# ── Connection (with auto-reconnect) ─────────────────────────────────────────
def _get_conn_params():
    return dict(
        host=os.getenv("POSTGRES_HOST", "postgres"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        user=os.getenv("POSTGRES_USER", "rps_user"),
        password=os.getenv("POSTGRES_PASSWORD", "rps_secure_2024"),
        dbname=os.getenv("POSTGRES_DB", "rps_db"),
    )


@st.cache_resource
def _get_connection():
    """Create a persistent PostgreSQL connection for the dashboard."""
    try:
        conn = psycopg2.connect(**_get_conn_params())
        conn.autocommit = True
        return conn
    except Exception as e:
        print(f"[db_connector] Connection error: {e}")
        return None


def _ensure_conn():
    """Get an active connection, reconnecting if necessary."""
    conn = _get_connection()
    if conn is None:
        return None
    try:
        # Test connection is still alive
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
        return conn
    except Exception:
        # Connection lost — clear cache and reconnect
        _get_connection.clear()
        try:
            conn = psycopg2.connect(**_get_conn_params())
            conn.autocommit = True
            return conn
        except Exception as e:
            print(f"[db_connector] Reconnection error: {e}")
            return None


def _run_query(query):
    """Execute a query and return a DataFrame, or empty DataFrame on error."""
    conn = _ensure_conn()
    if conn is None:
        return pd.DataFrame()
    try:
        return pd.read_sql(query, conn)
    except Exception as e:
        print(f"[db_connector] Query error: {e}")
        # Try to reconnect once
        _get_connection.clear()
        conn = _ensure_conn()
        if conn is None:
            return pd.DataFrame()
        try:
            return pd.read_sql(query, conn)
        except Exception as e2:
            print(f"[db_connector] Retry failed: {e2}")
            return pd.DataFrame()


# ── Overview (KPIs + charts) ──────────────────────────────────────────────────
@st.cache_data(ttl=120)
def fetch_overview_data():
    """Latest-cycle predictions joined with employee hierarchy."""
    return _run_query(
        """
        SELECT
            p.matricule,
            p.score_psy,
            p.niveau_risque,
            p.cause_risque,
            p.run_date,
            p.mois_cycle,
            COALESCE(e.hier_reseau_siege, 'Autre') AS hier_reseau_siege,
            COALESCE(e.hier_pole,         'Autre') AS hier_pole,
            COALESCE(e.hier_departement,  'Autre') AS hier_departement
        FROM predictions p
        JOIN employes e ON p.matricule = e.matricule
        WHERE p.mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
    """
    )


@st.cache_data(ttl=300)
def fetch_population_thresholds():
    """Calcule les seuils adaptatifs (p75, p90) sur l'ensemble de la population
    pour identifier les valeurs anormalement élevées ou basses."""
    return _run_query(
        """
        WITH abs_stat AS (
            SELECT matricule,
                   COALESCE(SUM(nombre_jours), 0)    AS jours_abs,
                   COALESCE(SUM(cert_psy), 0)        AS cert_psy,
                   COALESCE(SUM(nb_retards_mois), 0) AS retards
            FROM absences
            WHERE annee >= EXTRACT(YEAR FROM CURRENT_DATE)::int - 1
            GROUP BY matricule
        ),
        ev_stat AS (
            SELECT matricule, AVG(ecart_auto_n1) AS ecart, AVG(note_n1) AS note
            FROM evaluations
            WHERE annee >= EXTRACT(YEAR FROM CURRENT_DATE)::int - 2
            GROUP BY matricule
        ),
        cg_stat AS (
            SELECT DISTINCT ON (matricule) matricule, droits_restants_n AS solde
            FROM conges ORDER BY matricule, annee DESC
        )
        SELECT
            PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY jours_abs)    AS abs_p75,
            PERCENTILE_CONT(0.90) WITHIN GROUP (ORDER BY jours_abs)    AS abs_p90,
            PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY retards)      AS retards_p75,
            PERCENTILE_CONT(0.90) WITHIN GROUP (ORDER BY retards)      AS retards_p90,
            PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY ecart)        AS ecart_p75,
            PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY note)         AS note_p25,
            PERCENTILE_CONT(0.10) WITHIN GROUP (ORDER BY solde)        AS solde_p10,
            PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY solde)        AS solde_p25
        FROM abs_stat
        FULL OUTER JOIN ev_stat USING (matricule)
        FULL OUTER JOIN cg_stat USING (matricule)
    """
    )


@st.cache_data(ttl=120)
def fetch_risk_vs_normal():
    """Pour chaque indicateur, calcule le % d'employés présentant le signal
    chez les AT-RISQUE vs chez les NORMAUX. Plus l'écart est grand, plus
    le signal est un VRAI déclencheur du risque."""
    return _run_query(
        """
        WITH last_cycle AS (
            SELECT matricule, niveau_risque
            FROM predictions
            WHERE mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
        ),
        abs_agg AS (
            SELECT matricule,
                   COALESCE(SUM(nombre_jours), 0) AS jours_abs,
                   COALESCE(SUM(cert_psy), 0)     AS cert_psy,
                   COALESCE(SUM(nb_retards_mois), 0) AS retards
            FROM absences
            WHERE annee >= EXTRACT(YEAR FROM CURRENT_DATE)::int - 1
            GROUP BY matricule
        ),
        ev_agg AS (
            SELECT matricule, AVG(ecart_auto_n1) AS ecart, AVG(note_n1) AS note
            FROM evaluations
            WHERE annee >= EXTRACT(YEAR FROM CURRENT_DATE)::int - 2
            GROUP BY matricule
        ),
        cg_agg AS (
            SELECT DISTINCT ON (matricule) matricule, droits_restants_n AS solde
            FROM conges ORDER BY matricule, annee DESC
        ),
        form_agg AS (
            SELECT matricule, COUNT(*) AS nb_formations
            FROM formations
            WHERE date_debut >= CURRENT_DATE - INTERVAL '24 months'
            GROUP BY matricule
        ),
        merged AS (
            SELECT lc.matricule,
                   CASE WHEN lc.niveau_risque IN ('Élevé','Critique') THEN 1 ELSE 0 END AS at_risk,
                   COALESCE(a.jours_abs, 0) AS jours_abs,
                   COALESCE(a.cert_psy, 0)  AS cert_psy,
                   COALESCE(a.retards, 0)   AS retards,
                   e.ecart, e.note,
                   COALESCE(c.solde, 99) AS solde,
                   COALESCE(f.nb_formations, 0) AS nb_formations,
                   emp.anciennete_ans
            FROM last_cycle lc
            LEFT JOIN abs_agg a ON lc.matricule = a.matricule
            LEFT JOIN ev_agg  e ON lc.matricule = e.matricule
            LEFT JOIN cg_agg  c ON lc.matricule = c.matricule
            LEFT JOIN form_agg f ON lc.matricule = f.matricule
            LEFT JOIN employes emp ON lc.matricule = emp.matricule
        )
        SELECT
            SUM(at_risk)                                                 AS n_risk,
            SUM(1 - at_risk)                                             AS n_norm,
            SUM(CASE WHEN at_risk=1 AND cert_psy>0     THEN 1 ELSE 0 END) AS r_cert,
            SUM(CASE WHEN at_risk=0 AND cert_psy>0     THEN 1 ELSE 0 END) AS n_cert,
            SUM(CASE WHEN at_risk=1 AND jours_abs>15   THEN 1 ELSE 0 END) AS r_abs,
            SUM(CASE WHEN at_risk=0 AND jours_abs>15   THEN 1 ELSE 0 END) AS n_abs,
            SUM(CASE WHEN at_risk=1 AND retards>=5     THEN 1 ELSE 0 END) AS r_ret,
            SUM(CASE WHEN at_risk=0 AND retards>=5     THEN 1 ELSE 0 END) AS n_ret,
            SUM(CASE WHEN at_risk=1 AND solde<=5       THEN 1 ELSE 0 END) AS r_cg,
            SUM(CASE WHEN at_risk=0 AND solde<=5       THEN 1 ELSE 0 END) AS n_cg,
            SUM(CASE WHEN at_risk=1 AND ecart>1        THEN 1 ELSE 0 END) AS r_ec,
            SUM(CASE WHEN at_risk=0 AND ecart>1        THEN 1 ELSE 0 END) AS n_ec,
            SUM(CASE WHEN at_risk=1 AND note<3         THEN 1 ELSE 0 END) AS r_no,
            SUM(CASE WHEN at_risk=0 AND note<3         THEN 1 ELSE 0 END) AS n_no,
            SUM(CASE WHEN at_risk=1 AND nb_formations=0 THEN 1 ELSE 0 END) AS r_fo,
            SUM(CASE WHEN at_risk=0 AND nb_formations=0 THEN 1 ELSE 0 END) AS n_fo,
            SUM(CASE WHEN at_risk=1 AND anciennete_ans>10 AND nb_formations=0 THEN 1 ELSE 0 END) AS r_pl,
            SUM(CASE WHEN at_risk=0 AND anciennete_ans>10 AND nb_formations=0 THEN 1 ELSE 0 END) AS n_pl
        FROM merged
    """
    )


@st.cache_data(ttl=120)
def fetch_risk_drivers():
    """Pour chaque employé à risque (Élevé/Critique) du dernier cycle,
    récupère les indicateurs métier réels permettant de déduire les causes RPS."""
    return _run_query(
        """
        WITH risk_emp AS (
            SELECT matricule
            FROM predictions
            WHERE niveau_risque IN ('Élevé','Critique')
              AND mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
        ),
        abs_agg AS (
            SELECT a.matricule,
                   COALESCE(SUM(a.nombre_jours), 0)     AS total_jours_abs,
                   COALESCE(SUM(a.cert_psy), 0)         AS nb_cert_psy,
                   COALESCE(SUM(a.nb_retards_mois), 0)  AS nb_retards
            FROM absences a
            JOIN risk_emp r ON a.matricule = r.matricule
            WHERE a.annee >= EXTRACT(YEAR FROM CURRENT_DATE)::int - 1
            GROUP BY a.matricule
        ),
        ev_agg AS (
            SELECT matricule,
                   AVG(ecart_auto_n1) AS ecart_moy,
                   AVG(note_n1)       AS note_n1_moy
            FROM evaluations
            WHERE annee >= EXTRACT(YEAR FROM CURRENT_DATE)::int - 2
            GROUP BY matricule
        ),
        cg_agg AS (
            SELECT DISTINCT ON (matricule) matricule, droits_restants_n
            FROM conges
            ORDER BY matricule, annee DESC
        ),
        form_agg AS (
            SELECT matricule, COUNT(*) AS nb_formations
            FROM formations
            WHERE date_debut >= CURRENT_DATE - INTERVAL '24 months'
            GROUP BY matricule
        )
        SELECT r.matricule,
               COALESCE(a.total_jours_abs, 0) AS total_jours_abs,
               COALESCE(a.nb_cert_psy, 0)     AS nb_cert_psy,
               COALESCE(a.nb_retards, 0)      AS nb_retards,
               e.ecart_moy,
               e.note_n1_moy,
               COALESCE(c.droits_restants_n, 0) AS solde_conges,
               COALESCE(f.nb_formations, 0)     AS nb_formations,
               emp.anciennete_ans,
               emp.salaire_brut_mad
        FROM risk_emp r
        LEFT JOIN abs_agg  a ON r.matricule = a.matricule
        LEFT JOIN ev_agg   e ON r.matricule = e.matricule
        LEFT JOIN cg_agg   c ON r.matricule = c.matricule
        LEFT JOIN form_agg f ON r.matricule = f.matricule
        LEFT JOIN employes emp ON r.matricule = emp.matricule
    """
    )


@st.cache_data(ttl=300)
def fetch_risk_evolution():
    """Monthly average psychosocial risk score across all cycles."""
    return _run_query(
        """
        SELECT
            mois_cycle,
            ROUND(AVG(score_psy)::numeric, 2)                                      AS score_moyen,
            COUNT(*)                                                                AS total,
            SUM(CASE WHEN niveau_risque IN ('Élevé','Critique') THEN 1 ELSE 0 END) AS n_risque_eleve,
            ROUND(
                100.0 * SUM(CASE WHEN niveau_risque IN ('Élevé','Critique') THEN 1 ELSE 0 END)
                / NULLIF(COUNT(*), 0), 1
            )                                                                       AS pct_risque
        FROM predictions
        GROUP BY mois_cycle
        ORDER BY mois_cycle
    """
    )


# ── Employees (list + detail) ─────────────────────────────────────────────────
@st.cache_data(ttl=120)
def fetch_employees_data():
    """Full employee list with risk scores for the current cycle."""
    return _run_query(
        """
        SELECT
            p.matricule                                       AS "ID",
            e.prenom || ' ' || e.nom_naissance               AS "Nom",
            COALESCE(e.hier_reseau_siege, 'N/A')             AS "Lieu",
            COALESCE(e.poste, 'N/A')                         AS "Poste",
            COALESCE(e.hier_pole, 'N/A')                     AS "Pole",
            COALESCE(e.hier_departement, 'N/A')              AS "Departement",
            ROUND(p.score_psy::numeric * 100, 1)             AS "Score",
            p.niveau_risque                                   AS "Niveau Risque",
            COALESCE(p.cause_risque, 'Non spécifié')         AS "Cause Risque",
            e.sexe,
            e.situation_familiale,
            e.nb_enfants,
            e.niveau_etudes,
            e.anciennete_ans,
            e.type_contrat,
            e.qualification,
            e.date_entree,
            e.ville_residence,
            p.mois_cycle
        FROM predictions p
        JOIN employes e ON p.matricule = e.matricule
        WHERE p.mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
        ORDER BY p.score_psy DESC
    """
    )


# ── Alerts ────────────────────────────────────────────────────────────────────
@st.cache_data(ttl=120)
def fetch_alerts_data():
    """High/critical risk employees for the current cycle."""
    return _run_query(
        """
        SELECT
            'ALT-' || LPAD(p.id::text, 4, '0')           AS "Alert ID",
            TO_CHAR(p.run_date, 'DD/MM/YYYY')             AS "Date",
            p.matricule                                    AS "Matricule",
            e.prenom || ' ' || e.nom_naissance            AS "Nom",
            COALESCE(p.cause_risque, 'Non spécifié')      AS "Cause",
            ROUND(p.score_psy::numeric * 100, 1)          AS "Score",
            p.niveau_risque                               AS "Niveau",
            'Nouveau'                                     AS "Statut"
        FROM predictions p
        JOIN employes e ON p.matricule = e.matricule
        WHERE p.mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
          AND p.niveau_risque IN ('Élevé', 'Critique')
        ORDER BY p.score_psy DESC
    """
    )


# ── Model Champions (Performance IA) ─────────────────────────────────────────
@st.cache_data(ttl=300)
def fetch_model_champions():
    """Fetch all model champion records from the database, ordered by most recent."""
    return _run_query(
        """
        SELECT
            id,
            mois_cycle,
            model_name,
            mlflow_run_id,
            COALESCE(auc_roc, 0)   AS auc_roc,
            COALESCE(f1_score, 0)  AS f1_score,
            COALESCE(recall, 0)    AS recall,
            COALESCE(precision, 0) AS precision_val,
            COALESCE(mcc, 0)       AS mcc,
            target,
            statut,
            deployed_at,
            created_at
        FROM model_champions
        ORDER BY created_at DESC
    """
    )


# ── Pipeline Runs (Suivi Pipeline) ────────────────────────────────────────────
@st.cache_data(ttl=120)
def fetch_pipeline_runs():
    """Fetch pipeline execution history from the database."""
    return _run_query(
        """
        SELECT
            id,
            mois_cycle,
            phase,
            status,
            COALESCE(n_employees, 0)     AS n_employees,
            COALESCE(n_high_risk, 0)     AS n_high_risk,
            champion_before,
            champion_after,
            champion_improved,
            started_at,
            finished_at,
            error_message
        FROM pipeline_runs
        ORDER BY started_at DESC
        LIMIT 20
    """
    )


# ── Department Stats ──────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def fetch_department_stats():
    """Fetch risk stats per department for the latest cycle."""
    return _run_query(
        """
        SELECT
            COALESCE(e.hier_departement, 'Autre') AS departement,
            COUNT(DISTINCT p.matricule) AS nb_employes,
            ROUND(AVG(p.score_psy)::numeric * 100, 1) AS score_moyen,
            SUM(CASE WHEN p.niveau_risque IN ('Élevé','Critique') THEN 1 ELSE 0 END) AS nb_risque,
            ROUND(
                100.0 * SUM(CASE WHEN p.niveau_risque IN ('Élevé','Critique') THEN 1 ELSE 0 END)
                / NULLIF(COUNT(*), 0), 1
            ) AS pct_risque
        FROM predictions p
        JOIN employes e ON p.matricule = e.matricule
        WHERE p.mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
        GROUP BY e.hier_departement
        ORDER BY score_moyen DESC
    """
    )


# ── Employee Detail (for AI assistant) ────────────────────────────────────────
@st.cache_data(ttl=120)
def fetch_employee_detail(matricule):
    """Fetch detailed info for a single employee."""
    conn = _ensure_conn()
    if conn is None:
        return pd.DataFrame()
    try:
        return pd.read_sql(
            """
            SELECT
                e.matricule, e.prenom, e.nom_naissance, e.sexe,
                e.situation_familiale, e.nb_enfants, e.poste,
                e.hier_pole, e.hier_departement, e.hier_reseau_siege,
                e.anciennete_ans, e.type_contrat, e.qualification,
                p.score_psy, p.niveau_risque, p.cause_risque, p.mois_cycle
            FROM employes e
            LEFT JOIN predictions p ON e.matricule = p.matricule
                AND p.mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
            WHERE e.matricule = %(mat)s
        """,
            conn,
            params={"mat": matricule},
        )
    except Exception:
        return pd.DataFrame()
