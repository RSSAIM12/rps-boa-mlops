-- ═══════════════════════════════════════════════════════════
-- Schéma PostgreSQL — MLOps Pipeline RPS BOA
-- ═══════════════════════════════════════════════════════════

-- Création des bases de données séparées pour éviter les conflits de migration
CREATE DATABASE airflow_db;
CREATE DATABASE mlflow_db;

-- L'extension UUID doit être sur la base de données de données (rps_db par défaut)
\c rps_db;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ──────────────────────────────────────────────────────────
-- TABLE EMPLOYÉS
-- ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS employes (
    matricule             VARCHAR(20) PRIMARY KEY,
    nom_naissance         VARCHAR(100),
    prenom                VARCHAR(100),
    sexe                  CHAR(1),
    date_naissance        DATE,
    situation_familiale   VARCHAR(30),
    nb_enfants            INTEGER DEFAULT 0,
    niveau_etudes         VARCHAR(20),
    identifiant_emploi    VARCHAR(30),
    poste                 VARCHAR(200),
    unite_organisat       VARCHAR(200),
    niveau_pole           VARCHAR(200),
    niveau_direction      VARCHAR(200),
    id_departement        VARCHAR(20),
    hier_pole             VARCHAR(200), -- DGEPole/Region
    hier_direction        VARCHAR(200), -- Direction
    hier_departement      VARCHAR(200), -- Departement
    hier_division         VARCHAR(200), -- Division/CAF
    hier_service          VARCHAR(200), -- Service/Agence
    hier_type_uo          VARCHAR(50),  -- Type Uo
    hier_reseau_siege     VARCHAR(50),  -- Siege / Reseau
    ville_residence       VARCHAR(100),
    type_contrat          VARCHAR(20),
    qualification         VARCHAR(10),
    classification        VARCHAR(30),
    echelon               INTEGER DEFAULT 0,
    date_entree           DATE,
    anciennete_ans        NUMERIC(6,2),
    salaire_brut_mad      INTEGER,
    date_sortie_adm       DATE,
    mot_situation_sortie  VARCHAR(100),
    attrition             INTEGER DEFAULT 0,
    attrition_psy         INTEGER DEFAULT 0,
    annee_depart          INTEGER,
    created_at            TIMESTAMP DEFAULT NOW(),
    updated_at            TIMESTAMP DEFAULT NOW()
);

-- ──────────────────────────────────────────────────────────
-- TABLE ABSENCES
-- ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS absences (
    id                    SERIAL PRIMARY KEY,
    matricule             VARCHAR(20) REFERENCES employes(matricule) ON DELETE CASCADE,
    date_debut            DATE,
    date_fin              DATE,
    motif_absence         VARCHAR(50),
    motif_code            VARCHAR(10),
    nombre_jours          INTEGER,
    type_justificatif     VARCHAR(100),
    retard_matin          INTEGER DEFAULT 0,
    nb_retards_mois       INTEGER DEFAULT 0,
    cert_psy              INTEGER DEFAULT 0,
    annee                 INTEGER,
    unite_organisat       VARCHAR(200),
    identifiant_emploi    VARCHAR(30),
    created_at            TIMESTAMP DEFAULT NOW()
);

-- ──────────────────────────────────────────────────────────
-- TABLE EVALUATIONS
-- ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS evaluations (
    id                    SERIAL PRIMARY KEY,
    matricule             VARCHAR(20) REFERENCES employes(matricule) ON DELETE CASCADE,
    annee                 INTEGER,
    auto_evaluation       NUMERIC(4,2),
    note_n1               NUMERIC(4,2),
    note_n2               NUMERIC(4,2),
    potentiel             VARCHAR(20),
    souhait_moyen_terme   VARCHAR(100),
    ecart_auto_n1         NUMERIC(4,2),
    created_at            TIMESTAMP DEFAULT NOW(),
    CONSTRAINT uq_evaluations_mat_annee UNIQUE (matricule, annee)
);

-- ──────────────────────────────────────────────────────────
-- TABLE CONGÉS
-- ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS conges (
    id                    SERIAL PRIMARY KEY,
    matricule             VARCHAR(20) REFERENCES employes(matricule) ON DELETE CASCADE,
    annee                 INTEGER,
    droits_restants_n     INTEGER,
    total_solde           INTEGER,
    created_at            TIMESTAMP DEFAULT NOW(),
    CONSTRAINT uq_conges_mat_annee UNIQUE (matricule, annee)
);

-- ──────────────────────────────────────────────────────────
-- TABLE FORMATIONS
-- ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS formations (
    id                    SERIAL PRIMARY KEY,
    matricule             VARCHAR(20) REFERENCES employes(matricule) ON DELETE CASCADE,
    titre                 VARCHAR(300),
    categorie             VARCHAR(100),
    date_debut            DATE,
    date_fin              DATE,
    statut                VARCHAR(50),
    heures                INTEGER,
    created_at            TIMESTAMP DEFAULT NOW()
);

-- ──────────────────────────────────────────────────────────
-- TABLE MISSIONS
-- ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS missions (
    id                    SERIAL PRIMARY KEY,
    matricule             VARCHAR(20) REFERENCES employes(matricule) ON DELETE CASCADE,
    date_debut            DATE,
    date_fin              DATE,
    lieu_mission          VARCHAR(100),
    nature_mission        VARCHAR(100),
    montant_total         INTEGER,
    created_at            TIMESTAMP DEFAULT NOW()
);

-- ──────────────────────────────────────────────────────────
-- TABLE MOBILITÉS
-- ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS mobilites (
    id                    SERIAL PRIMARY KEY,
    matricule             VARCHAR(20) REFERENCES employes(matricule) ON DELETE CASCADE,
    date_debut            DATE,
    poste_dest            VARCHAR(200),
    unite_dest            VARCHAR(200),
    created_at            TIMESTAMP DEFAULT NOW()
);

-- ──────────────────────────────────────────────────────────
-- TABLE DIPLÔMES
-- ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS diplomes (
    id                    SERIAL PRIMARY KEY,
    matricule             VARCHAR(20) REFERENCES employes(matricule) ON DELETE CASCADE,
    niveau                VARCHAR(20),
    diplome               VARCHAR(200),
    specialite            VARCHAR(100),
    etablissement         VARCHAR(200),
    date_obtention        DATE,
    created_at            TIMESTAMP DEFAULT NOW()
);

-- ──────────────────────────────────────────────────────────
-- TABLE PRÉDICTIONS (résultats mensuels)
-- ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS predictions (
    id                    SERIAL PRIMARY KEY,
    run_date              DATE NOT NULL,
    mois_cycle            VARCHAR(7) NOT NULL,  -- ex: 2026-01
    matricule             VARCHAR(20) REFERENCES employes(matricule) ON DELETE CASCADE,
    score_attrition       NUMERIC(6,4),
    score_psy             NUMERIC(6,4),
    prediction_attrition  INTEGER DEFAULT 0,
    prediction_psy        INTEGER DEFAULT 0,
    niveau_risque         VARCHAR(20),
    cause_risque          TEXT,          -- Explication IA du risque
    hier_pole             VARCHAR(200),
    hier_direction        VARCHAR(200),
    hier_departement      VARCHAR(200),
    hier_division         VARCHAR(200),
    hier_service          VARCHAR(200),
    hier_type_uo          VARCHAR(50),
    model_champion        VARCHAR(50),
    mlflow_run_id         VARCHAR(100),
    created_at            TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_predictions_mois ON predictions(mois_cycle);
CREATE INDEX IF NOT EXISTS idx_predictions_mat  ON predictions(matricule);
CREATE INDEX IF NOT EXISTS idx_predictions_score ON predictions(score_psy DESC);

-- ──────────────────────────────────────────────────────────
-- TABLE HISTORIQUE CHAMPIONS (model registry local)
-- ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS model_champions (
    id                    SERIAL PRIMARY KEY,
    mois_cycle            VARCHAR(7) NOT NULL,
    model_name            VARCHAR(50),
    mlflow_run_id         VARCHAR(100),
    mlflow_model_uri      VARCHAR(300),
    auc_roc               NUMERIC(6,4),
    f1_score              NUMERIC(6,4),
    recall                NUMERIC(6,4),
    precision             NUMERIC(6,4),
    mcc                   NUMERIC(6,4),
    ks_stat               NUMERIC(6,4),
    target                VARCHAR(30),   -- 'Attrition' ou 'Attrition_PSY'
    statut                VARCHAR(20) DEFAULT 'candidate', -- 'candidate' | 'champion' | 'retired'
    deployed_at           TIMESTAMP,
    created_at            TIMESTAMP DEFAULT NOW()
);

-- ──────────────────────────────────────────────────────────
-- TABLE ALERTES EMAIL
-- ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS alerts_log (
    id                    SERIAL PRIMARY KEY,
    mois_cycle            VARCHAR(7) NOT NULL,
    alert_type            VARCHAR(50),   -- 'employee_risk' | 'dept_risk' | 'new_champion'
    matricule             VARCHAR(20),
    departement           VARCHAR(200),
    score_risque          NUMERIC(6,4),
    niveau_risque         VARCHAR(20),
    recipient             VARCHAR(200),
    sent_at               TIMESTAMP DEFAULT NOW(),
    status                VARCHAR(20) DEFAULT 'sent'
);

-- ──────────────────────────────────────────────────────────
-- TABLE PIPELINE RUNS (log des exécutions DAG)
-- ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS pipeline_runs (
    id                    SERIAL PRIMARY KEY,
    mois_cycle            VARCHAR(7) NOT NULL,
    phase                 VARCHAR(30),   -- 'prediction' | 'training'
    status                VARCHAR(20),   -- 'running' | 'success' | 'failed'
    n_employees           INTEGER,
    n_high_risk           INTEGER,
    champion_before       VARCHAR(50),
    champion_after        VARCHAR(50),
    champion_improved     BOOLEAN,
    started_at            TIMESTAMP DEFAULT NOW(),
    finished_at           TIMESTAMP,
    error_message         TEXT
);

-- ──────────────────────────────────────────────────────────
-- VUE : Dernières prédictions par employé
-- ──────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW v_latest_predictions AS
SELECT DISTINCT ON (p.matricule)
    p.matricule,
    e.prenom,
    e.nom_naissance,
    e.poste,
    e.unite_organisat,
    e.niveau_pole,
    e.salaire_brut_mad,
    e.anciennete_ans,
    e.qualification,
    p.mois_cycle,
    p.score_attrition,
    p.score_psy,
    p.prediction_attrition,
    p.prediction_psy,
    p.niveau_risque,
    p.model_champion,
    p.run_date
FROM predictions p
JOIN employes e ON p.matricule = e.matricule
ORDER BY p.matricule, p.run_date DESC;

-- ──────────────────────────────────────────────────────────
-- VUE : Statistiques par département
-- ──────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW v_dept_risk_stats AS
SELECT
    e.unite_organisat,
    e.niveau_pole,
    COUNT(DISTINCT p.matricule)                                     AS nb_employes,
    ROUND(AVG(p.score_psy)::NUMERIC, 4)                            AS score_psy_moy,
    ROUND(AVG(p.score_attrition)::NUMERIC, 4)                      AS score_attrition_moy,
    SUM(CASE WHEN p.niveau_risque IN ('Élevé','Critique') THEN 1 ELSE 0 END) AS nb_haut_risque,
    ROUND(100.0 * SUM(CASE WHEN p.niveau_risque IN ('Élevé','Critique') THEN 1 ELSE 0 END)
          / NULLIF(COUNT(DISTINCT p.matricule), 0), 2)              AS pct_haut_risque,
    MAX(p.mois_cycle)                                               AS dernier_cycle
FROM predictions p
JOIN employes e ON p.matricule = e.matricule
WHERE p.mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
GROUP BY e.unite_organisat, e.niveau_pole
ORDER BY score_psy_moy DESC;

COMMENT ON TABLE employes IS 'Table principale employés BOA (6000 enregistrements)';
COMMENT ON TABLE predictions IS 'Prédictions mensuelles — générées avec le modèle champion AVANT entraînement';
COMMENT ON TABLE model_champions IS 'Historique des champions — nouveau champion déployé au cycle suivant';

-- ──────────────────────────────────────────────────────────
-- TABLE POINTAGE (heures supplémentaires)
-- Référence : Karasek & Theorell (1990) — Axe 1 INRS
-- ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS pointage (
    id                    SERIAL PRIMARY KEY,
    matricule             VARCHAR(20) REFERENCES employes(matricule) ON DELETE CASCADE,
    annee                 INTEGER,
    mois                  INTEGER CHECK (mois BETWEEN 1 AND 12),
    nb_heures_sup         NUMERIC(5,1) DEFAULT 0,
    nb_jours_travailles   INTEGER DEFAULT 22,
    created_at            TIMESTAMP DEFAULT NOW(),
    CONSTRAINT uq_pointage_mat_annee_mois UNIQUE (matricule, annee, mois)
);
CREATE INDEX IF NOT EXISTS idx_pointage_mat  ON pointage(matricule);
CREATE INDEX IF NOT EXISTS idx_pointage_year ON pointage(annee);

-- ──────────────────────────────────────────────────────────
-- TABLE HISTORIQUE RESPONSABLE (turnover manager)
-- Référence : Siegrist ERI (1996) — instabilité managériale
-- ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS historique_responsable (
    id                    SERIAL PRIMARY KEY,
    matricule             VARCHAR(20) REFERENCES employes(matricule) ON DELETE CASCADE,
    responsable_matricule VARCHAR(20),
    date_debut            DATE NOT NULL,
    date_fin              DATE,
    created_at            TIMESTAMP DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_histresp_mat ON historique_responsable(matricule);

-- ──────────────────────────────────────────────────────────
-- TABLE SANCTIONS (conflits disciplinaires)
-- Référence : INRS Axe 4 — Rapports sociaux dégradés
-- ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS sanctions (
    id                    SERIAL PRIMARY KEY,
    matricule             VARCHAR(20) REFERENCES employes(matricule) ON DELETE CASCADE,
    type_sanction         VARCHAR(50),   -- Avertissement | Blâme | Mise à pied | Rappel à l'ordre
    date_sanction         DATE,
    motif                 TEXT,
    gravite               INTEGER DEFAULT 1 CHECK (gravite BETWEEN 1 AND 3),
    annee                 INTEGER,
    created_at            TIMESTAMP DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_sanctions_mat  ON sanctions(matricule);
CREATE INDEX IF NOT EXISTS idx_sanctions_year ON sanctions(annee);
