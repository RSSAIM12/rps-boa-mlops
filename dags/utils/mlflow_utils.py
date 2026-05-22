"""
mlflow_utils.py — Helpers MLflow pour le pipeline RPS BOA
"""

import os

import mlflow.sklearn
import pandas as pd
from mlflow.tracking import MlflowClient

import mlflow

MLFLOW_URI = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow:5000")
EXPERIMENT_ATT = "RPS_BOA_Attrition"
EXPERIMENT_PSY = "RPS_BOA_AttritionPSY"
MODEL_NAME_ATT = "rps_boa_attrition_champion"
MODEL_NAME_PSY = "rps_boa_psy_champion"


def get_client() -> MlflowClient:
    mlflow.set_tracking_uri(MLFLOW_URI)
    return MlflowClient()


def get_or_create_experiment(name: str) -> str:
    mlflow.set_tracking_uri(MLFLOW_URI)
    exp = mlflow.get_experiment_by_name(name)
    if exp is None:
        return mlflow.create_experiment(name)
    return exp.experiment_id


def log_model_run(
    model,
    model_name: str,
    metrics: dict,
    params: dict,
    mois_cycle: str,
    target: str,
    feature_names: list,
) -> str:
    """
    Logge un modèle dans MLflow et retourne le run_id.
    """
    mlflow.set_tracking_uri(MLFLOW_URI)
    exp_name = EXPERIMENT_ATT if target == "Attrition" else EXPERIMENT_PSY
    exp_id = get_or_create_experiment(exp_name)

    with mlflow.start_run(experiment_id=exp_id, run_name=f"{model_name}_{mois_cycle}") as run:
        mlflow.set_tags(
            {
                "model_name": model_name,
                "mois_cycle": mois_cycle,
                "target": target,
                "n_features": len(feature_names),
            }
        )
        mlflow.log_params(params)
        mlflow.log_metrics(metrics)
        mlflow.log_param("feature_names_count", len(feature_names))

        sig = mlflow.models.infer_signature(
            pd.DataFrame(columns=feature_names),
            (
                model.predict_proba(pd.DataFrame([[0] * len(feature_names)], columns=feature_names))
                if hasattr(model, "predict_proba")
                else None
            ),
        )
        mlflow.sklearn.log_model(model, "model", signature=sig)

    return run.info.run_id


def register_champion(run_id: str, model_reg_name: str) -> str:
    """Enregistre le modèle dans le Model Registry MLflow."""
    mlflow.set_tracking_uri(MLFLOW_URI)
    client = get_client()
    model_uri = f"runs:/{run_id}/model"
    try:
        client.create_registered_model(model_reg_name)
    except Exception:
        pass
    mv = client.create_model_version(
        name=model_reg_name,
        source=model_uri,
        run_id=run_id,
    )
    return f"models:/{model_reg_name}/{mv.version}"


def get_production_model(target: str):
    """
    Charge le modèle actuellement en production depuis le Registry.
    Retourne (model, run_id) ou (None, None) si aucun champion.
    """
    mlflow.set_tracking_uri(MLFLOW_URI)
    client = get_client()
    model_reg_name = MODEL_NAME_ATT if target == "Attrition" else MODEL_NAME_PSY
    try:
        versions = client.get_latest_versions(model_reg_name, stages=["Production"])
        if not versions:
            # Si pas encore de stage Production, prendre le dernier
            versions = client.get_latest_versions(model_reg_name)
        if versions:
            mv = versions[0]
            model = mlflow.sklearn.load_model(f"models:/{model_reg_name}/{mv.version}")
            return model, mv.run_id
    except Exception:
        pass
    return None, None


def rag_retrieve_best_params(target: str, n_runs: int = 10) -> list:
    """
    RAG MLflow : récupère les N meilleures runs passées
    et retourne leurs hyperparamètres pour warm-start.
    """
    mlflow.set_tracking_uri(MLFLOW_URI)
    exp_name = EXPERIMENT_ATT if target == "Attrition" else EXPERIMENT_PSY
    exp = mlflow.get_experiment_by_name(exp_name)
    if exp is None:
        return []

    runs = mlflow.search_runs(
        experiment_ids=[exp.experiment_id],
        filter_string="metrics.auc_roc > 0",
        order_by=["metrics.auc_roc DESC"],
        max_results=n_runs,
    )
    if runs.empty:
        return []

    results = []
    for _, row in runs.iterrows():
        params = {k.replace("params.", ""): v for k, v in row.items() if k.startswith("params.") and pd.notna(v)}
        metrics = {k.replace("metrics.", ""): v for k, v in row.items() if k.startswith("metrics.") and pd.notna(v)}
        results.append(
            {
                "run_id": row["run_id"],
                "model_name": row.get("tags.model_name", "unknown"),
                "mois_cycle": row.get("tags.mois_cycle", ""),
                "params": params,
                "metrics": metrics,
                "auc": metrics.get("auc_roc", 0),
            }
        )
    return results


def get_all_runs_summary(target: str) -> pd.DataFrame:
    """Retourne un DataFrame de toutes les runs pour le dashboard."""
    mlflow.set_tracking_uri(MLFLOW_URI)
    exp_name = EXPERIMENT_ATT if target == "Attrition" else EXPERIMENT_PSY
    exp = mlflow.get_experiment_by_name(exp_name)
    if exp is None:
        return pd.DataFrame()
    return mlflow.search_runs(
        experiment_ids=[exp.experiment_id],
        order_by=["metrics.auc_roc DESC"],
        max_results=100,
    )
