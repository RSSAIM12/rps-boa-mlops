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
          AND e.attrition = 0   -- employés actifs uniquement (exclut les partis)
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
    """Comparaison at-risque vs normaux avec seuils adaptatifs (percentiles pop.).
    Chaque seuil est calculé dynamiquement depuis la population réelle — pas de
    valeur fixe. Référence : approche percentile INRS / HAS (2017)."""
    return _run_query(
        """
        WITH last_cycle AS (
            SELECT p.matricule, p.niveau_risque
            FROM predictions p
            JOIN employes e ON p.matricule = e.matricule
            WHERE p.mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
              AND e.attrition = 0   -- employés actifs uniquement
        ),
        abs_agg AS (
            SELECT matricule,
                   COALESCE(SUM(nombre_jours), 0)      AS jours_abs,
                   COALESCE(SUM(cert_psy), 0)          AS cert_psy,
                   COALESCE(SUM(nb_retards_mois), 0)   AS retards,
                   COUNT(*)                             AS nb_abs
            FROM absences
            WHERE annee >= EXTRACT(YEAR FROM CURRENT_DATE)::int - 1
            GROUP BY matricule
        ),
        ev_agg AS (
            SELECT matricule,
                   AVG(ecart_auto_n1) AS ecart,
                   AVG(note_n1)       AS note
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
        -- 9. Heures supplémentaires (Karasek Axe 1 — surcharge chronique)
        pt_agg AS (
            SELECT matricule,
                   AVG(nb_heures_sup)  AS hsup_moy,
                   SUM(nb_heures_sup)  AS hsup_total
            FROM pointage
            WHERE annee >= EXTRACT(YEAR FROM CURRENT_DATE)::int - 1
            GROUP BY matricule
        ),
        -- 10. Turnover manager (Siegrist ERI — instabilité managériale)
        resp_agg AS (
            SELECT matricule,
                   COUNT(*) AS nb_chgt_manager
            FROM historique_responsable
            WHERE date_debut >= CURRENT_DATE - INTERVAL '36 months'
            GROUP BY matricule
        ),
        -- 11. Sanctions disciplinaires (INRS Axe 4 — rapports sociaux dégradés)
        sanc_agg AS (
            SELECT matricule,
                   COUNT(*)          AS nb_sanctions,
                   MAX(gravite)      AS gravite_max
            FROM sanctions
            WHERE annee >= EXTRACT(YEAR FROM CURRENT_DATE)::int - 2
            GROUP BY matricule
        ),
        merged AS (
            SELECT lc.matricule,
                   CASE WHEN lc.niveau_risque IN ('Élevé','Critique') THEN 1 ELSE 0 END AS at_risk,
                   COALESCE(a.jours_abs, 0)       AS jours_abs,
                   COALESCE(a.cert_psy, 0)        AS cert_psy,
                   COALESCE(a.retards, 0)         AS retards,
                   COALESCE(a.nb_abs, 0)          AS nb_abs,
                   e.ecart,
                   e.note,
                   CASE WHEN c.solde IS NOT NULL AND c.solde < 200 THEN c.solde ELSE NULL END AS solde,
                   COALESCE(f.nb_formations, 0)   AS nb_formations,
                   emp.anciennete_ans,
                   COALESCE(pt.hsup_moy, 0)       AS hsup_moy,
                   COALESCE(r.nb_chgt_manager, 0) AS nb_chgt_manager,
                   COALESCE(s.nb_sanctions, 0)    AS nb_sanctions,
                   COALESCE(s.gravite_max, 0)     AS gravite_max
            FROM last_cycle lc
            LEFT JOIN abs_agg  a   ON lc.matricule = a.matricule
            LEFT JOIN ev_agg   e   ON lc.matricule = e.matricule
            LEFT JOIN cg_agg   c   ON lc.matricule = c.matricule
            LEFT JOIN form_agg f   ON lc.matricule = f.matricule
            LEFT JOIN employes emp ON lc.matricule = emp.matricule
            LEFT JOIN pt_agg   pt  ON lc.matricule = pt.matricule
            LEFT JOIN resp_agg r   ON lc.matricule = r.matricule
            LEFT JOIN sanc_agg s   ON lc.matricule = s.matricule
        ),
        -- Seuils adaptatifs calculés sur TOUTE la population (pas de valeur fixe)
        stats AS (
            SELECT
                AVG(jours_abs)                                                              AS avg_abs,
                PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY jours_abs)                    AS p75_abs,
                PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY retards)                      AS p75_ret,
                PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY solde)
                    FILTER (WHERE solde IS NOT NULL)                                        AS p25_cg,
                PERCENTILE_CONT(0.35) WITHIN GROUP (ORDER BY note)
                    FILTER (WHERE note IS NOT NULL)                                         AS p35_note,
                PERCENTILE_CONT(0.65) WITHIN GROUP (ORDER BY COALESCE(ecart, 0))           AS p65_ecart,
                PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY anciennete_ans)
                    FILTER (WHERE anciennete_ans IS NOT NULL)                               AS med_anc,
                PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY hsup_moy)                     AS p75_hsup,
                AVG(hsup_moy)                                                               AS avg_hsup
            FROM merged
        ),
        enriched AS (
            SELECT m.*, s.*  FROM merged m CROSS JOIN stats s
        )
        SELECT
            SUM(at_risk)    AS n_risk,
            SUM(1-at_risk)  AS n_norm,

            -- 1. Certificat psychiatrique — signal clinique direct (CIM-11 OMS 2022)
            SUM(CASE WHEN at_risk=1 AND cert_psy > 0                                THEN 1 ELSE 0 END) AS r_cert,
            SUM(CASE WHEN at_risk=0 AND cert_psy > 0                                THEN 1 ELSE 0 END) AS n_cert,

            -- 2. Absentéisme élevé — top 25% population (Karasek & Theorell, 1990)
            SUM(CASE WHEN at_risk=1 AND jours_abs > p75_abs                         THEN 1 ELSE 0 END) AS r_abs,
            SUM(CASE WHEN at_risk=0 AND jours_abs > p75_abs                         THEN 1 ELSE 0 END) AS n_abs,

            -- 3. Retards répétés — top 25% population (MBI Maslach, 1981)
            SUM(CASE WHEN at_risk=1 AND retards > p75_ret                           THEN 1 ELSE 0 END) AS r_ret,
            SUM(CASE WHEN at_risk=0 AND retards > p75_ret                           THEN 1 ELSE 0 END) AS n_ret,

            -- 4. Solde congés faible — bas 25% population (Sonnenschein et al., 2007)
            SUM(CASE WHEN at_risk=1 AND solde < p25_cg                              THEN 1 ELSE 0 END) AS r_cg,
            SUM(CASE WHEN at_risk=0 AND solde < p25_cg                              THEN 1 ELSE 0 END) AS n_cg,

            -- 5. Déséquilibre auto-éval — top 35% population (ERI Siegrist, 1996)
            SUM(CASE WHEN at_risk=1 AND COALESCE(ecart,0) > p65_ecart               THEN 1 ELSE 0 END) AS r_ec,
            SUM(CASE WHEN at_risk=0 AND COALESCE(ecart,0) > p65_ecart               THEN 1 ELSE 0 END) AS n_ec,

            -- 6. Note N+1 dégradée — bas 35% population (Siegrist ERI, 1996)
            SUM(CASE WHEN at_risk=1 AND note < p35_note                             THEN 1 ELSE 0 END) AS r_no,
            SUM(CASE WHEN at_risk=0 AND note < p35_note                             THEN 1 ELSE 0 END) AS n_no,

            -- 7. Aucune formation (24 mois) — (JD-R Bakker & Demerouti, 2007)
            SUM(CASE WHEN at_risk=1 AND nb_formations = 0                           THEN 1 ELSE 0 END) AS r_fo,
            SUM(CASE WHEN at_risk=0 AND nb_formations = 0                           THEN 1 ELSE 0 END) AS n_fo,

            -- 8. Plafonnement carrière — ancienneté > médiane + 0 formation (Siegrist ERI)
            SUM(CASE WHEN at_risk=1 AND anciennete_ans > med_anc AND nb_formations=0 THEN 1 ELSE 0 END) AS r_pl,
            SUM(CASE WHEN at_risk=0 AND anciennete_ans > med_anc AND nb_formations=0 THEN 1 ELSE 0 END) AS n_pl,

            -- 9. Surcharge horaire — heures sup > p75 population (Karasek Axe 1)
            SUM(CASE WHEN at_risk=1 AND hsup_moy > p75_hsup                         THEN 1 ELSE 0 END) AS r_hsup,
            SUM(CASE WHEN at_risk=0 AND hsup_moy > p75_hsup                         THEN 1 ELSE 0 END) AS n_hsup,

            -- 10. Instabilité managériale — ≥2 changements/3 ans (ERI Siegrist)
            SUM(CASE WHEN at_risk=1 AND nb_chgt_manager >= 2                        THEN 1 ELSE 0 END) AS r_tmgr,
            SUM(CASE WHEN at_risk=0 AND nb_chgt_manager >= 2                        THEN 1 ELSE 0 END) AS n_tmgr,

            -- 11. Sanctions disciplinaires — ≥1 sanction/2 ans (INRS Axe 4)
            SUM(CASE WHEN at_risk=1 AND nb_sanctions >= 1                           THEN 1 ELSE 0 END) AS r_sanc,
            SUM(CASE WHEN at_risk=0 AND nb_sanctions >= 1                           THEN 1 ELSE 0 END) AS n_sanc,

            -- Valeurs des seuils (pour affichage transparent dans le dashboard)
            AVG(p75_abs)   AS thr_abs,
            AVG(p75_ret)   AS thr_ret,
            AVG(p25_cg)    AS thr_cg,
            AVG(p35_note)  AS thr_note,
            AVG(p65_ecart) AS thr_ecart,
            AVG(avg_abs)   AS mean_abs,
            AVG(p75_hsup)  AS thr_hsup,
            AVG(avg_hsup)  AS mean_hsup
        FROM enriched
    """
    )


@st.cache_data(ttl=120)
def fetch_risk_drivers():
    """Pour chaque employé à risque (Élevé/Critique) du dernier cycle,
    récupère les indicateurs métier réels permettant de déduire les causes RPS."""
    return _run_query(
        """
        WITH risk_emp AS (
            SELECT p.matricule
            FROM predictions p
            JOIN employes e ON p.matricule = e.matricule
            WHERE p.niveau_risque IN ('Élevé','Critique')
              AND p.mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
              AND e.attrition = 0   -- employés actifs uniquement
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
        FROM predictions p
        JOIN employes e ON p.matricule = e.matricule
        WHERE e.attrition = 0   -- employés actifs uniquement
        GROUP BY mois_cycle
        ORDER BY mois_cycle
    """
    )


# ── Employees (list + detail) ─────────────────────────────────────────────────
@st.cache_data(ttl=120)
def fetch_employees_data():
    """Full employee list with risk scores + raw RPS indicators for cause attribution."""
    return _run_query(
        """
        WITH ab_agg AS (
            SELECT
                matricule,
                COUNT(*)                                                                  AS ab_nb_total,
                COALESCE(SUM(nombre_jours), 0)                                            AS ab_jours_total,
                COALESCE(AVG(nombre_jours), 0)                                            AS ab_duree_moy,
                COALESCE(SUM(cert_psy), 0)                                                AS ab_nb_cert_psy,
                COALESCE(SUM(nb_retards_mois), 0)                                         AS ab_nb_retards,
                ROUND(
                    100.0 * SUM(CASE WHEN motif_code = 'IRR' THEN 1 ELSE 0 END)
                    / NULLIF(COUNT(*), 0), 1
                )                                                                         AS ab_pct_irr
            FROM absences
            GROUP BY matricule
        ),
        ev_agg AS (
            SELECT
                matricule,
                ROUND(AVG(note_n1)::numeric, 2)          AS ev_note_n1_moy,
                ROUND(AVG(ecart_auto_n1)::numeric, 2)    AS ev_ecart_moy,
                COUNT(*)                                  AS ev_nb_annees
            FROM evaluations
            GROUP BY matricule
        ),
        cg_agg AS (
            SELECT
                matricule,
                COALESCE(MIN(droits_restants_n), 0)   AS cg_solde_min,
                COALESCE(AVG(droits_restants_n), 0)   AS cg_solde_moy
            FROM conges
            GROUP BY matricule
        ),
        fo_agg AS (
            SELECT
                matricule,
                COUNT(*)                                                         AS form_nb,
                SUM(CASE WHEN statut ILIKE '%absent%' THEN 1 ELSE 0 END)        AS form_absent
            FROM formations
            GROUP BY matricule
        ),
        mob_agg AS (
            SELECT matricule, COUNT(*) AS mob_nb
            FROM mobilites
            GROUP BY matricule
        ),
        pt_agg AS (
            SELECT matricule,
                   ROUND(AVG(nb_heures_sup)::numeric, 1)  AS pt_hsup_moy,
                   ROUND(SUM(nb_heures_sup)::numeric, 0)  AS pt_hsup_total
            FROM pointage
            WHERE annee >= EXTRACT(YEAR FROM CURRENT_DATE)::int - 1
            GROUP BY matricule
        ),
        resp_agg AS (
            SELECT matricule,
                   COUNT(*) AS resp_nb_chgt
            FROM historique_responsable
            WHERE date_debut >= CURRENT_DATE - INTERVAL '36 months'
            GROUP BY matricule
        ),
        sanc_agg AS (
            SELECT matricule,
                   COUNT(*)      AS sanc_nb,
                   MAX(gravite)  AS sanc_gravite_max,
                   STRING_AGG(type_sanction, ', ' ORDER BY date_sanction DESC) AS sanc_types
            FROM sanctions
            WHERE annee >= EXTRACT(YEAR FROM CURRENT_DATE)::int - 2
            GROUP BY matricule
        )
        SELECT
            p.matricule                                       AS "ID",
            e.prenom || ' ' || e.nom_naissance               AS "Nom",
            COALESCE(e.hier_reseau_siege, 'N/A')             AS "Lieu",
            COALESCE(e.poste, 'N/A')                         AS "Poste",
            COALESCE(e.hier_pole, 'N/A')                     AS "Pole",
            COALESCE(e.hier_departement, 'N/A')              AS "Departement",
            ROUND(p.score_psy::numeric * 100, 1)             AS "Score",
            p.niveau_risque                                   AS "Niveau Risque",
            COALESCE(p.cause_risque, '')                     AS "Cause Risque",
            e.sexe,
            e.situation_familiale,
            e.nb_enfants,
            e.niveau_etudes,
            COALESCE(e.anciennete_ans, 0)                    AS anciennete_ans,
            e.type_contrat,
            e.qualification,
            e.date_entree,
            e.ville_residence,
            p.mois_cycle,
            -- Indicateurs RPS bruts pour l'explication des causes
            COALESCE(ab.ab_nb_total,     0)   AS ab_nb_total,
            COALESCE(ab.ab_jours_total,  0)   AS ab_jours_total,
            COALESCE(ab.ab_duree_moy,    0)   AS ab_duree_moy,
            COALESCE(ab.ab_nb_cert_psy,  0)   AS ab_nb_cert_psy,
            COALESCE(ab.ab_nb_retards,   0)   AS ab_nb_retards,
            COALESCE(ab.ab_pct_irr,      0)   AS ab_pct_irr,
            COALESCE(ev.ev_note_n1_moy,  3.0) AS ev_note_n1_moy,
            COALESCE(ev.ev_ecart_moy,    0)   AS ev_ecart_moy,
            COALESCE(cg.cg_solde_min,    30)  AS cg_solde_min,
            COALESCE(fo.form_nb,         0)   AS form_nb,
            COALESCE(fo.form_absent,     0)   AS form_absent,
            COALESCE(mob.mob_nb,         0)   AS mob_nb,
            -- Nouveaux indicateurs RPS
            COALESCE(pt.pt_hsup_moy,     0)   AS pt_hsup_moy,
            COALESCE(pt.pt_hsup_total,   0)   AS pt_hsup_total,
            COALESCE(rp.resp_nb_chgt,    0)   AS resp_nb_chgt,
            COALESCE(sc.sanc_nb,         0)   AS sanc_nb,
            COALESCE(sc.sanc_gravite_max, 0)  AS sanc_gravite_max,
            COALESCE(sc.sanc_types,      '')  AS sanc_types
        FROM predictions p
        JOIN employes e ON p.matricule = e.matricule
        LEFT JOIN ab_agg  ab  ON ab.matricule  = p.matricule
        LEFT JOIN ev_agg  ev  ON ev.matricule  = p.matricule
        LEFT JOIN cg_agg  cg  ON cg.matricule  = p.matricule
        LEFT JOIN fo_agg  fo  ON fo.matricule  = p.matricule
        LEFT JOIN mob_agg mob ON mob.matricule = p.matricule
        LEFT JOIN pt_agg  pt  ON pt.matricule  = p.matricule
        LEFT JOIN resp_agg rp ON rp.matricule  = p.matricule
        LEFT JOIN sanc_agg sc ON sc.matricule  = p.matricule
        WHERE p.mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
          AND e.attrition = 0   -- employés actifs uniquement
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
          AND e.attrition = 0   -- employés actifs uniquement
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
          AND e.attrition = 0   -- employés actifs uniquement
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
