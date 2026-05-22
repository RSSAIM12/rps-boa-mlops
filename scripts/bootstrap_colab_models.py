import os
import pickle

import pandas as pd
from sqlalchemy import text

import mlflow
from dags.utils.db_utils import get_engine


def bootstrap_models():
    # Configuration MLflow
    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"))

    models = [
        {"target": "Attrition", "file": "models_from_colab/modele_attrition.pkl", "experiment": "RPS_BOA_Attrition"},
        {
            "target": "Attrition_PSY",
            "file": "models_from_colab/modele_attrition_psy.pkl",
            "experiment": "RPS_BOA_AttritionPSY",
        },
    ]

    engine = get_engine()

    for m_info in models:
        target = m_info["target"]
        path = m_info["file"]
        exp_name = m_info["experiment"]

        if not os.path.exists(path):
            print(f"File {path} not found, skipping...")
            continue

        print(f"Importing {target} model from {path}...")

        # Charger le bundle
        with open(path, "rb") as f:
            bundle = pickle.load(f)

        # Créer/Set experiment
        mlflow.set_experiment(exp_name)

        with mlflow.start_run(run_name=f"Imported_Colab_{target}") as run:
            # Log metrics if available
            if "metrics" in bundle:
                mlflow.log_metrics(
                    {
                        "auc_roc": bundle["metrics"].get("AUC", 0),
                        "f1": bundle["metrics"].get("F1", 0),
                        "recall": bundle["metrics"].get("Rec", 0),
                        "mcc": bundle["metrics"].get("MCC", 0),
                        "ks_stat": bundle["metrics"].get("KS", 0),
                    }
                )

            # Log model
            model = bundle["model"]
            mlflow.sklearn.log_model(model, "model")
            run_id = run.info.run_id
            model_uri = f"runs:/{run_id}/model"

            # Register in Model Registry
            reg_name = f"rps_boa_{target.lower()}_champion"
            mlflow.register_model(model_uri, reg_name)

            # Update model_champions table
            with engine.begin() as conn:
                # Retire current champion
                conn.execute(
                    text(
                        """
                    UPDATE model_champions SET statut='retired'
                    WHERE target=:target AND statut='champion'
                """
                    ),
                    {"target": target},
                )

                # Insert new champion
                conn.execute(
                    text(
                        """
                    INSERT INTO model_champions
                    (mois_cycle, model_name, mlflow_run_id, mlflow_model_uri,
                     auc_roc, f1_score, recall, precision, mcc, ks_stat, target, statut, deployed_at)
                    VALUES
                    (:mois, :name, :run_id, :uri, :auc, :f1, :rec, :prec, :mcc, :ks, :target, 'champion', NOW())
                """
                    ),
                    {
                        "mois": "COLAB",
                        "name": bundle.get("best_name", "ImportedModel"),
                        "run_id": run_id,
                        "uri": model_uri,
                        "auc": bundle["metrics"].get("AUC", 0),
                        "f1": bundle["metrics"].get("F1", 0),
                        "rec": bundle["metrics"].get("Rec", 0),
                        "prec": bundle["metrics"].get("Prec", 0),
                        "mcc": bundle["metrics"].get("MCC", 0),
                        "ks": bundle["metrics"].get("KS", 0),
                        "target": target,
                    },
                )

        print(f"✅ {target} model imported and registered as Champion.")

    engine.dispose()


if __name__ == "__main__":
    # Ensure env vars are set or provide defaults
    os.environ.setdefault("MLFLOW_TRACKING_URI", "http://localhost:5000")
    os.environ.setdefault("POSTGRES_HOST", "localhost")  # Running from host probably
    os.environ.setdefault("POSTGRES_PORT", "5432")
    os.environ.setdefault("POSTGRES_DB", "rps_db")
    os.environ.setdefault("POSTGRES_USER", "rps_user")
    os.environ.setdefault("POSTGRES_PASSWORD", "rps_secure_2024")

    bootstrap_models()
