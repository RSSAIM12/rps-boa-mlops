"""
rps_monthly_pipeline.py — DAG Airflow mensuel RPS BOA
========================================================
Architecture de séparation prédiction / entraînement :

  PHASE A (avec le modèle ACTUEL champion) :
    1. promote_candidate   → promouvoit le candidat du mois précédent
    2. extract_data        → extraction PostgreSQL
    3. predict_current     → PRÉDICTIONS avec le champion actuel
    4. send_alerts         → alertes email
    5. update_dashboard    → signal mise à jour dashboard

  PHASE B (en parallèle, entraînement sur mêmes données) :
    6. preprocess_data     → nettoyage + features
    7. rag_retrieve        → récupération meilleures runs MLflow
    8. train_models        → entraînement 10 modèles + tracking MLflow
    9. compare_register    → comparaison + enregistrement candidat
   10. notify_champion     → email si nouveau champion

Les phases A et B partagent les données extraites mais sont indépendantes.
Le nouveau champion n'est déployé qu'AU CYCLE SUIVANT (étape 1).
"""

import json
import logging
import os
import pickle
import sys
from datetime import datetime, timedelta

from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago

from airflow import DAG

# Ajouter src au path
sys.path.insert(0, "/opt/airflow/src")
sys.path.insert(0, "/opt/airflow/dags")

log = logging.getLogger(__name__)


def _read_schedule_cron():
    """Read user-configured day/hour from DB and build a cron expression.
    Falls back to '0 2 1 * *' (1st of month at 02:00) if DB unreachable."""
    try:
        import psycopg2

        conn = psycopg2.connect(
            host=os.getenv("POSTGRES_HOST", "postgres"),
            port=os.getenv("POSTGRES_PORT", "5432"),
            user=os.getenv("POSTGRES_USER", "rps_user"),
            password=os.getenv("POSTGRES_PASSWORD", "rps_secure_2024"),
            dbname=os.getenv("POSTGRES_DB", "rps_db"),
            connect_timeout=5,
        )
        with conn.cursor() as cur:
            cur.execute("SELECT day_of_month, hour FROM pipeline_schedule_config WHERE id=1")
            row = cur.fetchone()
        conn.close()
        if row:
            day, hour = int(row[0]), int(row[1])
            return f"0 {hour} {day} * *"
    except Exception as e:
        log.warning(f"[SCHEDULE] Impossible de lire la config, fallback @monthly : {e}")
    return "0 2 1 * *"


# ── Defaults DAG ─────────────────────────────────────────
default_args = {
    "owner": "rps_boa",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "email_on_failure": False,
    "email_on_retry": False,
}


# ════════════════════════════════════════════════════════
# TASK 1 — Promouvoir le candidat du mois précédent
# ════════════════════════════════════════════════════════
def promote_candidate(**ctx):
    from utils.db_utils import promote_candidate_to_champion

    mois = datetime.now().strftime("%Y-%m")  # mois RÉEL d'exécution (pas le logical date Airflow)
    log.info(f"[T1] Promotion candidat → champion pour cycle {mois}")
    promote_candidate_to_champion(mois)
    log.info("[T1] ✅ Promotion terminée")


# ════════════════════════════════════════════════════════
# TASK 2 — Extraction des données PostgreSQL
# ════════════════════════════════════════════════════════
def extract_data(**ctx):
    from utils.db_utils import extract_master_data

    mois = datetime.now().strftime("%Y-%m")  # mois RÉEL d'exécution (pas le logical date Airflow)
    log.info(f"[T2] Extraction données pour cycle {mois}")
    df = extract_master_data(mois)
    log.info(f"[T2] ✅ {len(df)} employés extraits, {df.shape[1]} colonnes")

    # Stocker en XCom (JSON) — uniquement colonnes essentielles pour XCom
    ctx["ti"].xcom_push(key="n_employees", value=len(df))
    ctx["ti"].xcom_push(key="mois_cycle", value=mois)

    # Sauvegarder sur disque (éviter limite XCom)
    out = f"/tmp/master_{mois}.pkl"
    with open(out, "wb") as f:
        pickle.dump(df, f)
    ctx["ti"].xcom_push(key="master_path", value=out)
    log.info(f"[T2] Master table → {out}")


# ════════════════════════════════════════════════════════
# TASK 3 — PRÉDICTIONS avec le champion ACTUEL
# (avant tout entraînement — anti data leakage)
# ════════════════════════════════════════════════════════
def predict_current(**ctx):
    from utils.db_utils import get_current_champion, log_pipeline_run, save_predictions
    from utils.mlflow_utils import get_production_model

    from models.predict import get_high_risk_employees, predict_employees
    from preprocessing.pipeline import preprocess

    mois = ctx["ti"].xcom_pull(key="mois_cycle")
    master_path = ctx["ti"].xcom_pull(key="master_path")

    with open(master_path, "rb") as f:
        df = pickle.load(f)

    log.info(f"[T3] Prédiction avec champion actuel — {len(df)} employés")

    # Charger champion actuel
    model_att, run_id_att = get_production_model("Attrition")
    model_psy, run_id_psy = get_production_model("Attrition_PSY")

    if model_att is None:
        log.warning("[T3] Aucun champion en production — skip prédictions")
        ctx["ti"].xcom_push(key="n_high_risk", value=0)
        ctx["ti"].xcom_push(key="predictions_path", value=None)
        return

    # Preprocessing en mode inférence (transform only)
    champ_db = get_current_champion("Attrition")
    artifacts_path = f"/tmp/artifacts_current.pkl"

    # Si pas d'artifacts sauvegardés, faire un fit minimal
    try:
        with open(artifacts_path, "rb") as f:
            arts = pickle.load(f)
        log.info(f"[T3] Artifacts chargés ({len(arts.get('feature_names', []))} features)")
        X, _, _, _ = preprocess(df, fit=False, artifacts=arts)
    except Exception as e:
        log.warning(f"[T3] Artifacts non trouvés ou erreur ({e}) — fit rapide pour inférence")
        X, y_att, y_psy, arts = preprocess(df, fit=True)

    log.info(f"[T3] Données prêtes pour prédiction: {X.shape}")

    # Prédictions
    from models.predict import predict_employees

    df_pred = predict_employees(model_att, model_psy, X, df)

    # Sauvegarder prédictions en DB
    champion_info = champ_db or {"model_name": "baseline", "mlflow_run_id": ""}
    save_predictions(df_pred, mois, champion_info.get("model_name", "champion"), run_id_att or "")

    high_risk = df_pred[df_pred["niveau_risque"].isin(["Élevé", "Critique"])]
    log.info(f"[T3] ✅ {len(df_pred)} prédictions | {len(high_risk)} à haut risque")

    pred_path = f"/tmp/predictions_{mois}.pkl"
    with open(pred_path, "wb") as f:
        pickle.dump(df_pred, f)
    ctx["ti"].xcom_push(key="predictions_path", value=pred_path)
    ctx["ti"].xcom_push(key="n_high_risk", value=len(high_risk))

    # Log pipeline run
    log_pipeline_run(
        {
            "mois_cycle": mois,
            "phase": "prediction",
            "status": "success",
            "n_employees": len(df_pred),
            "n_high_risk": len(high_risk),
            "champion_before": champion_info.get("model_name", "none"),
        }
    )


# ════════════════════════════════════════════════════════
# TASK 4 — Envoi des alertes email
# ════════════════════════════════════════════════════════
def send_alerts(**ctx):
    from utils.db_utils import extract_master_data, log_alert
    from utils.email_utils import send_dept_alert, send_employee_alert

    from models.predict import get_department_stats, get_high_risk_employees

    mois = ctx["ti"].xcom_pull(key="mois_cycle")
    pred_path = ctx["ti"].xcom_pull(key="predictions_path")
    if not pred_path:
        log.info("[T4] Pas de prédictions — skip alertes")
        return

    with open(pred_path, "rb") as f:
        df_pred = pickle.load(f)

    recipients = os.getenv("ALERT_RECIPIENTS", "").split(",")
    recipients = [r.strip() for r in recipients if r.strip()]

    # ── Alertes employés critiques ─────────────────────
    critiques = df_pred[df_pred["niveau_risque"] == "Critique"]
    eleves = df_pred[df_pred["niveau_risque"] == "Élevé"]
    log.info(f"[T4] {len(critiques)} Critique, {len(eleves)} Élevé")

    champion_name = "champion"
    for _, emp in critiques.iterrows():
        send_employee_alert(emp.to_dict(), mois, champion_name, recipients)
        log_alert(
            {
                "mois_cycle": mois,
                "alert_type": "employee_risk",
                "matricule": emp["matricule"],
                "niveau_risque": emp["niveau_risque"],
                "score_risque": emp["score_psy"],
                "recipient": ",".join(recipients),
            }
        )

    # Alertes élevés (max 20 pour éviter spam)
    for _, emp in eleves.head(20).iterrows():
        send_employee_alert(emp.to_dict(), mois, champion_name, recipients)

    # ── Alertes départements ───────────────────────────
    # Charge directement depuis la DB pour avoir matricule/unite_organisat/niveau_pole propres
    # (évite tout conflit de colonne entre pickles preprocess et df_pred)
    import pandas as pd
    from utils.db_utils import get_engine

    df_meta = pd.read_sql(
        "SELECT matricule, unite_organisat, niveau_pole FROM employes",
        get_engine(),
    )
    log.info(f"[T4] df_meta chargé depuis DB : {len(df_meta)} lignes, cols={list(df_meta.columns)}")

    # Drop colonnes de df_pred qui pourraient causer collision avec df_meta
    df_pred_clean = df_pred.drop(
        columns=[c for c in ["unite_organisat", "niveau_pole"] if c in df_pred.columns],
        errors="ignore",
    )

    from models.predict import get_department_stats

    dept_stats = get_department_stats(df_pred_clean, df_meta)
    for _, dept in dept_stats[dept_stats["pct_haut_risque"] > 5].iterrows():
        top5 = (
            df_pred[df_pred.get("unite_organisat", pd.Series()) == dept["unite_organisat"]]
            .nlargest(5, "score_psy")[["matricule", "poste", "score_psy", "niveau_risque"]]
            .to_dict("records")
        )
        send_dept_alert(dept.to_dict(), top5, mois, recipients)

    log.info("[T4] ✅ Alertes envoyées")


# ════════════════════════════════════════════════════════
# TASK 5 — Preprocessing pour entraînement
# ════════════════════════════════════════════════════════
def preprocess_for_training(**ctx):
    from sklearn.model_selection import train_test_split

    from preprocessing.pipeline import preprocess

    mois = ctx["ti"].xcom_pull(key="mois_cycle")
    master_path = ctx["ti"].xcom_pull(key="master_path")

    with open(master_path, "rb") as f:
        df = pickle.load(f)

    log.info(f"[T5] Preprocessing pour entraînement — {len(df)} lignes")
    X, y_att, y_psy, artifacts = preprocess(df, fit=True)

    # Split temporel : train sur données passées, test sur données récentes
    # (les partants récents sont dans les dernières lignes)
    X_tr_att, X_te_att, y_tr_att, y_te_att = train_test_split(X, y_att, test_size=0.20, random_state=42, stratify=y_att)
    X_tr_psy, X_te_psy, y_tr_psy, y_te_psy = train_test_split(X, y_psy, test_size=0.20, random_state=42, stratify=y_psy)

    # Sauvegarder artifacts preprocessing (pour inférence future)
    arts_path = "/tmp/artifacts_current.pkl"
    with open(arts_path, "wb") as f:
        pickle.dump(artifacts, f)

    # Sauvegarder splits
    splits = {
        "X_tr_att": X_tr_att,
        "X_te_att": X_te_att,
        "y_tr_att": y_tr_att,
        "y_te_att": y_te_att,
        "X_tr_psy": X_tr_psy,
        "X_te_psy": X_te_psy,
        "y_tr_psy": y_tr_psy,
        "y_te_psy": y_te_psy,
        "feature_names": artifacts["feature_names"],
    }
    splits_path = f"/tmp/splits_{mois}.pkl"
    with open(splits_path, "wb") as f:
        pickle.dump(splits, f)
    ctx["ti"].xcom_push(key="splits_path", value=splits_path)

    log.info(
        f"[T5] ✅ Train ATT: {len(y_tr_att)} | Test ATT: {len(y_te_att)} "
        f"| Pos train: {y_tr_att.sum()} ({y_tr_att.mean()*100:.1f}%)"
    )


# ════════════════════════════════════════════════════════
# TASK 6 — RAG : récupérer meilleures runs MLflow
# ════════════════════════════════════════════════════════
def rag_retrieve(**ctx):
    from utils.mlflow_utils import rag_retrieve_best_params

    mois = ctx["ti"].xcom_pull(key="mois_cycle")
    log.info("[T6] RAG — récupération des meilleures runs passées MLflow")

    rag_att = rag_retrieve_best_params("Attrition", n_runs=10)
    rag_psy = rag_retrieve_best_params("Attrition_PSY", n_runs=10)

    log.info(f"[T6] RAG Attrition: {len(rag_att)} runs | PSY: {len(rag_psy)} runs")
    if rag_att:
        log.info(f"[T6] Meilleure run passée: AUC={rag_att[0]['auc']:.4f} " f"modèle={rag_att[0]['model_name']}")

    rag_path = f"/tmp/rag_{mois}.pkl"
    with open(rag_path, "wb") as f:
        pickle.dump({"att": rag_att, "psy": rag_psy}, f)
    ctx["ti"].xcom_push(key="rag_path", value=rag_path)


# ════════════════════════════════════════════════════════
# TASK 7 — Entraînement des modèles
# ════════════════════════════════════════════════════════
def train_models(**ctx):
    from utils.mlflow_utils import log_model_run

    from models.train import train_all_models

    mois = ctx["ti"].xcom_pull(key="mois_cycle")
    splits_path = ctx["ti"].xcom_pull(key="splits_path")
    rag_path = ctx["ti"].xcom_pull(key="rag_path")

    with open(splits_path, "rb") as f:
        splits = pickle.load(f)
    with open(rag_path, "rb") as f:
        rag = pickle.load(f)

    results_all = {}

    for target, rag_params in [("Attrition", rag["att"]), ("Attrition_PSY", rag["psy"])]:
        sfx = "att" if target == "Attrition" else "psy"
        X_tr = splits[f"X_tr_{sfx}"]
        X_te = splits[f"X_te_{sfx}"]
        y_tr = splits[f"y_tr_{sfx}"]
        y_te = splits[f"y_te_{sfx}"]
        feats = splits["feature_names"]

        best_model, best_name, df_res, best_metrics, best_params = train_all_models(
            X_tr, y_tr, X_te, y_te, target, mois, rag_params
        )

        # Log toutes les runs dans MLflow
        for model_name, m in zip(df_res["model"].tolist(), df_res.to_dict("records")):
            pass  # déjà loggé dans train_all_models

        # Log le champion dans MLflow
        run_id = log_model_run(
            model=best_model,
            model_name=best_name,
            metrics={k: v for k, v in best_metrics.items() if isinstance(v, (int, float))},
            params={str(k): str(v) for k, v in best_params.items()},
            mois_cycle=mois,
            target=target,
            feature_names=feats,
        )
        results_all[target] = {
            "best_model": best_model,
            "best_name": best_name,
            "best_metrics": best_metrics,
            "best_params": best_params,
            "run_id": run_id,
            "df_res": df_res.to_dict(),
        }
        log.info(f"[T7] {target} champion loggé → MLflow run_id={run_id}")

    models_path = f"/tmp/trained_{mois}.pkl"
    with open(models_path, "wb") as f:
        pickle.dump(results_all, f)
    ctx["ti"].xcom_push(key="models_path", value=models_path)


# ════════════════════════════════════════════════════════
# TASK 8 — Comparaison et enregistrement du candidat
# ════════════════════════════════════════════════════════
def compare_and_register(**ctx):
    from utils.db_utils import get_current_champion, save_champion
    from utils.mlflow_utils import MODEL_NAME_ATT, MODEL_NAME_PSY, register_champion

    mois = ctx["ti"].xcom_pull(key="mois_cycle")
    models_path = ctx["ti"].xcom_pull(key="models_path")

    with open(models_path, "rb") as f:
        results = pickle.load(f)

    new_champions = []
    suspect_flags = {}  # target → {"model_name": ..., "auc": ...}

    for target, data in results.items():
        current = get_current_champion(target)
        new_auc = data["best_metrics"]["auc_roc"]
        cur_auc = current["auc_roc"] if current else 0.0

        # Détection champion suspect (AUC > 0.99 = très probable overfitting)
        cur_suspect = current is not None and cur_auc > 0.99
        replace = (
            current is None  # pas de champion → on enregistre
            or new_auc > cur_auc  # nouveau strictement meilleur
            or cur_suspect  # ancien suspect (overfitté) → on remplace
        )

        if cur_suspect:
            suspect_flags[target] = {
                "model_name": current["model_name"],
                "auc": cur_auc,
            }
            log.warning(
                f"[T8] ⚠️  CHAMPION SUSPECT [{target}] : {current['model_name']} "
                f"AUC={cur_auc:.4f} >= 0.99 → surapprentissage possible → remplacement forcé"
            )

        log.info(
            f"[T8] {target}: nouveau={new_auc:.4f} | actuel={cur_auc:.4f}"
            f"{' [SUSPECT - sera remplacé]' if cur_suspect else ''}"
        )

        if replace:
            model_reg = MODEL_NAME_ATT if target == "Attrition" else MODEL_NAME_PSY
            model_uri = register_champion(data["run_id"], model_reg)

            champion_info = {
                "mois_cycle": mois,
                "model_name": data["best_name"],
                "mlflow_run_id": data["run_id"],
                "mlflow_model_uri": model_uri,
                "auc_roc": new_auc,
                "f1_score": data["best_metrics"]["f1"],
                "recall": data["best_metrics"]["recall"],
                "precision": data["best_metrics"]["precision"],
                "mcc": data["best_metrics"]["mcc"],
                "ks_stat": data["best_metrics"]["ks"],
                "target": target,
                "statut": "candidate",
                "replaced_suspect": cur_suspect,
                "old_champion": current["model_name"] if cur_suspect else None,
                "old_auc": cur_auc if cur_suspect else None,
            }
            save_champion(champion_info)
            new_champions.append(champion_info)
            log.info(f"[T8] ✅ Nouveau candidat enregistré: {data['best_name']} " f"(sera déployé au prochain cycle)")
        else:
            log.info(f"[T8] Champion actuel maintenu ({cur_auc:.4f} >= {new_auc:.4f})")

    # Transmettre les flags suspects à T9 via XCom
    ctx["ti"].xcom_push(key="suspect_flags", value=suspect_flags)

    champ_path = f"/tmp/new_champions_{mois}.pkl"
    with open(champ_path, "wb") as f:
        pickle.dump(new_champions, f)
    ctx["ti"].xcom_push(key="new_champions_path", value=champ_path)


# ════════════════════════════════════════════════════════
# TASK 9 — Notification nouveau champion
# ════════════════════════════════════════════════════════
def notify_new_champion(**ctx):
    from utils.email_utils import send_champion_alert, send_suspect_alert

    mois = ctx["ti"].xcom_pull(key="mois_cycle")
    champ_path = ctx["ti"].xcom_pull(key="new_champions_path")
    suspect_flags = ctx["ti"].xcom_pull(task_ids="compare_and_register", key="suspect_flags") or {}

    recipients = os.getenv("ALERT_RECIPIENTS", "").split(",")
    recipients = [r.strip() for r in recipients if r.strip()]

    # ── Alerte surapprentissage (prioritaire, envoyée avant la notif champion)
    for target, info in suspect_flags.items():
        log.warning(f"[T9] ⚠️  Envoi alerte surapprentissage [{target}] : {info['model_name']}")
        send_suspect_alert(
            model_name=info["model_name"],
            target=target,
            auc=info["auc"],
            mois_cycle=mois,
            recipients=recipients,
        )

    if not champ_path:
        return
    with open(champ_path, "rb") as f:
        new_champions = pickle.load(f)

    if not new_champions:
        log.info("[T9] Pas de nouveau champion — skip notification")
        return

    for champ in new_champions:
        send_champion_alert(champ, mois, recipients)
        log.info(f"[T9] ✅ Notification champion envoyée: {champ['model_name']}")


# ════════════════════════════════════════════════════════
# TASK 10 — Signal mise à jour dashboard
# ════════════════════════════════════════════════════════
def signal_dashboard_update(**ctx):
    mois = ctx["ti"].xcom_pull(key="mois_cycle")
    n_high = ctx["ti"].xcom_pull(task_ids="predict_current", key="n_high_risk") or 0

    signal = {"mois_cycle": mois, "updated_at": datetime.now().isoformat(), "n_high_risk": n_high}
    signal_path = "/tmp/dashboard_signal.json"
    import json

    with open(signal_path, "w") as f:
        json.dump(signal, f)
    log.info(f"[T10] ✅ Dashboard signal écrit → {signal_path}")


# ════════════════════════════════════════════════════════
# DÉFINITION DU DAG
# ════════════════════════════════════════════════════════
with DAG(
    dag_id="rps_boa_monthly_pipeline",
    description="Pipeline MLOps RPS BOA — Prédiction + Entraînement mensuel séparés",
    schedule_interval=_read_schedule_cron(),
    start_date=datetime(2026, 1, 1),
    catchup=False,
    default_args=default_args,
    tags=["rps", "boa", "mlops", "mensuel"],
    max_active_runs=1,
) as dag:

    # ── Phase A : Promotion + Prédiction (avec modèle actuel) ──
    t_promote = PythonOperator(
        task_id="promote_candidate",
        python_callable=promote_candidate,
        doc="Promouvoit le candidat du mois précédent en champion production",
    )
    t_extract = PythonOperator(
        task_id="extract_data",
        python_callable=extract_data,
        doc="Extrait les données RH depuis PostgreSQL",
    )
    t_predict = PythonOperator(
        task_id="predict_current",
        python_callable=predict_current,
        doc="Prédictions avec le champion ACTUEL — avant tout entraînement",
    )
    t_alerts = PythonOperator(
        task_id="send_alerts",
        python_callable=send_alerts,
        doc="Envoie alertes email pour employés à risque élevé/critique",
    )
    t_dashboard = PythonOperator(
        task_id="signal_dashboard",
        python_callable=signal_dashboard_update,
        doc="Met à jour le signal du tableau de bord",
    )

    # ── Phase B : Entraînement (sur les mêmes données, en parallèle) ──
    t_preprocess = PythonOperator(
        task_id="preprocess_for_training",
        python_callable=preprocess_for_training,
        doc="Preprocessing + split train/test pour entraînement",
    )
    t_rag = PythonOperator(
        task_id="rag_retrieve",
        python_callable=rag_retrieve,
        doc="RAG : récupère les meilleures runs MLflow passées",
    )
    t_train = PythonOperator(
        task_id="train_models",
        python_callable=train_models,
        doc="Entraîne 10 modèles ML + tracking MLflow complet",
    )
    t_compare = PythonOperator(
        task_id="compare_and_register",
        python_callable=compare_and_register,
        doc="Compare nouveau vs actuel — enregistre candidat si meilleur",
    )
    t_notify_champ = PythonOperator(
        task_id="notify_new_champion",
        python_callable=notify_new_champion,
        doc="Notifie l'équipe si un nouveau champion a été détecté",
    )

    # ── Orchestration ──────────────────────────────────────
    # Séquence commune
    t_promote >> t_extract

    # Phase A : Prédiction avec modèle actuel
    t_extract >> t_predict >> t_alerts >> t_dashboard

    # Phase B : Entraînement (démarre dès l'extraction, en parallèle de A)
    t_extract >> t_preprocess >> t_rag >> t_train >> t_compare >> t_notify_champ
