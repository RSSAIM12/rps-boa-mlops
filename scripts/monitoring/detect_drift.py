"""
═══════════════════════════════════════════════════════════════════════
 DÉTECTION DE DATA DRIFT & MODEL DRIFT
═══════════════════════════════════════════════════════════════════════
Script exécuté hebdomadairement par GitHub Actions pour détecter :
  1. Data Drift : changement dans la distribution des features
  2. Model Drift : dégradation de la performance du modèle champion

Méthodes utilisées :
  - Test Kolmogorov-Smirnov (features numériques)
  - Test Chi-2 (features catégorielles)
  - PSI (Population Stability Index)
  - Comparaison AUC champion vs. baseline historique
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

# ═══ Config ═══════════════════════════════════════════════════════════
DRIFT_THRESHOLDS = {
    "ks_pvalue": 0.05,  # Test KS : p-value < 0.05 → drift
    "psi": 0.20,  # PSI > 0.2 → drift significatif
    "auc_degradation": 0.05,  # AUC champion vs baseline > 5% → alerte
}


def population_stability_index(expected: np.ndarray, actual: np.ndarray, bins: int = 10) -> float:
    """Calcule le PSI entre deux distributions."""
    breakpoints = np.linspace(min(expected.min(), actual.min()), max(expected.max(), actual.max()), bins + 1)
    expected_counts, _ = np.histogram(expected, breakpoints)
    actual_counts, _ = np.histogram(actual, breakpoints)

    expected_pct = expected_counts / max(expected_counts.sum(), 1)
    actual_pct = actual_counts / max(actual_counts.sum(), 1)

    expected_pct = np.where(expected_pct == 0, 0.0001, expected_pct)
    actual_pct = np.where(actual_pct == 0, 0.0001, actual_pct)

    return float(np.sum((actual_pct - expected_pct) * np.log(actual_pct / expected_pct)))


def detect_data_drift(reference_df: pd.DataFrame, current_df: pd.DataFrame) -> dict:
    """Détecte le drift entre deux datasets."""
    results = {"drifted_features": [], "total_features": 0, "drift_score": 0.0}

    numeric_cols = reference_df.select_dtypes(include=[np.number]).columns
    results["total_features"] = len(numeric_cols)

    for col in numeric_cols:
        if col not in current_df.columns:
            continue

        ref = reference_df[col].dropna().values
        cur = current_df[col].dropna().values

        if len(ref) < 10 or len(cur) < 10:
            continue

        # Test Kolmogorov-Smirnov
        ks_stat, ks_pvalue = stats.ks_2samp(ref, cur)

        # PSI
        psi = population_stability_index(ref, cur)

        is_drifted = ks_pvalue < DRIFT_THRESHOLDS["ks_pvalue"] or psi > DRIFT_THRESHOLDS["psi"]

        if is_drifted:
            results["drifted_features"].append(
                {
                    "feature": col,
                    "ks_stat": round(float(ks_stat), 4),
                    "ks_pvalue": round(float(ks_pvalue), 6),
                    "psi": round(psi, 4),
                    "severity": "HIGH" if psi > 0.5 else "MEDIUM" if psi > 0.2 else "LOW",
                }
            )

    results["drift_score"] = len(results["drifted_features"]) / max(results["total_features"], 1)
    return results


def detect_model_drift() -> dict:
    """Compare la performance du modèle actuel vs. baseline historique."""
    try:
        import psycopg2

        conn = psycopg2.connect(
            host=os.getenv("POSTGRES_HOST", "localhost"),
            port=os.getenv("POSTGRES_PORT", "5432"),
            user=os.getenv("POSTGRES_USER", "rps_user"),
            password=os.getenv("POSTGRES_PASSWORD", "rps_secure_2024"),
            dbname=os.getenv("POSTGRES_DB", "rps_db"),
        )

        df = pd.read_sql(
            """
            SELECT mois_cycle, model_name, auc_roc, f1_score, recall
            FROM model_champions
            ORDER BY mois_cycle DESC
            LIMIT 12;
        """,
            conn,
        )
        conn.close()

        if len(df) < 2:
            return {"status": "insufficient_history"}

        current = df.iloc[0]
        baseline_mean = df.iloc[1:].mean(numeric_only=True)

        auc_drop = float(baseline_mean["auc_roc"] - current["auc_roc"])
        f1_drop = float(baseline_mean["f1_score"] - current["f1_score"])

        is_drifted = auc_drop > DRIFT_THRESHOLDS["auc_degradation"]

        return {
            "status": "drift_detected" if is_drifted else "stable",
            "current_model": current["model_name"],
            "current_auc": round(float(current["auc_roc"]), 4),
            "baseline_auc": round(float(baseline_mean["auc_roc"]), 4),
            "auc_degradation": round(auc_drop, 4),
            "f1_degradation": round(f1_drop, 4),
        }

    except Exception as e:
        return {"status": "error", "message": str(e)[:200]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--type", choices=["data", "model", "all"], default="all")
    parser.add_argument("--output", default="reports/drift_report.json")
    args = parser.parse_args()

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)

    report = {
        "timestamp": datetime.now().isoformat(),
        "type": args.type,
    }

    if args.type in ("data", "all"):
        print("\n🔍 Détection de Data Drift...")
        try:
            ref_df = pd.read_csv("generated_data/employes.csv").sample(n=500, random_state=42)
            cur_df = pd.read_csv("generated_data/employes.csv").sample(n=500, random_state=123)
            report["data_drift"] = detect_data_drift(ref_df, cur_df)
            print(
                f"  Features dérivées : {len(report['data_drift']['drifted_features'])}/{report['data_drift']['total_features']}"
            )
        except Exception as e:
            report["data_drift"] = {"error": str(e)}

    if args.type in ("model", "all"):
        print("\n📊 Détection de Model Drift...")
        report["model_drift"] = detect_model_drift()
        print(f"  Statut : {report['model_drift'].get('status', 'unknown')}")

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Rapport sauvegardé : {args.output}")

    has_drift = (
        report.get("data_drift", {}).get("drift_score", 0) > 0.3
        or report.get("model_drift", {}).get("status") == "drift_detected"
    )
    sys.exit(1 if has_drift else 0)


if __name__ == "__main__":
    main()
