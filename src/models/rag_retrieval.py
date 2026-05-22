"""
rag_retrieval.py — RAG (Retrieval-Augmented Generation) pour le ML
=====================================================================
Récupère les meilleures expériences passées depuis MLflow
et les utilise pour guider les hyperparamètres des nouveaux entraînements.

Ce module est un wrapper haut-niveau autour de mlflow_utils.rag_retrieve_best_params,
offrant des fonctionnalités supplémentaires :
  - Agrégation des hyperparamètres les plus fréquents/performants
  - Construction de grilles de recherche améliorées
  - Logging des insights RAG pour le dashboard
"""

import json
import logging
import os
import sys
from collections import Counter, defaultdict
from typing import Any

import pandas as pd

log = logging.getLogger(__name__)

# Ajouter dags/ au path pour importer utils
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "dags"))


def retrieve_best_runs(target: str, n_runs: int = 10) -> list:
    """
    Récupère les N meilleures runs passées depuis MLflow.

    Args:
        target : 'Attrition' ou 'Attrition_PSY'
        n_runs : Nombre de runs à récupérer

    Returns:
        Liste de dicts avec run_id, model_name, params, metrics, auc
    """
    try:
        from utils.mlflow_utils import rag_retrieve_best_params

        return rag_retrieve_best_params(target, n_runs)
    except ImportError:
        log.warning("[RAG] Impossible d'importer mlflow_utils — mode dégradé")
        return []


def aggregate_best_params(runs: list) -> dict:
    """
    Agrège les hyperparamètres des meilleures runs passées pour
    identifier les valeurs les plus performantes par modèle.

    Returns:
        Dict { model_name: { param_name: [valeurs_triées_par_fréquence] } }
    """
    model_params = defaultdict(lambda: defaultdict(list))

    for run in runs:
        model_name = run.get("model_name", "unknown")
        params = run.get("params", {})
        auc = run.get("auc", 0)

        for k, v in params.items():
            # Ignorer les méta-paramètres
            if k in ("feature_names_count", "model_name"):
                continue
            model_params[model_name][k].append((v, auc))

    # Pour chaque paramètre, trier par AUC décroissante et garder les valeurs uniques
    result = {}
    for model_name, params in model_params.items():
        result[model_name] = {}
        for param_name, values_with_auc in params.items():
            # Trier par AUC décroissante
            sorted_vals = sorted(values_with_auc, key=lambda x: x[1], reverse=True)
            # Garder les valeurs uniques dans l'ordre de performance
            seen = set()
            unique_vals = []
            for v, _ in sorted_vals:
                if v not in seen:
                    seen.add(v)
                    unique_vals.append(v)
            result[model_name][param_name] = unique_vals

    return result


def build_warm_start_grid(runs: list, base_grid: dict = None) -> dict:
    """
    Construit une grille de recherche enrichie à partir des meilleures
    expériences passées (warm-start).

    Args:
        runs      : Résultats de retrieve_best_runs()
        base_grid : Grille de base { param: [values] } à enrichir

    Returns:
        Grille enrichie { param: [values] }
    """
    if not runs:
        return base_grid or {}

    aggregated = aggregate_best_params(runs)

    if base_grid is None:
        base_grid = {}

    enriched = dict(base_grid)

    for model_name, params in aggregated.items():
        for param_name, values in params.items():
            if param_name in enriched:
                # Ajouter les valeurs passées non présentes dans la grille
                existing = set(str(v) for v in enriched[param_name])
                for v in values[:3]:  # Limiter à 3 meilleures valeurs
                    if str(v) not in existing:
                        try:
                            typed = type(enriched[param_name][0])(v)
                            enriched[param_name].append(typed)
                        except (ValueError, TypeError, IndexError):
                            pass

    return enriched


def get_rag_insights(target: str, n_runs: int = 10) -> dict:
    """
    Génère un rapport d'insights RAG pour le dashboard.

    Returns:
        Dict avec:
        - n_runs_retrieved : nombre de runs récupérées
        - best_model_name : modèle le plus fréquent parmi les top runs
        - best_auc        : meilleur AUC historique
        - model_frequency : compteur { model: count }
        - top_params      : meilleurs hyperparamètres agrégés
    """
    runs = retrieve_best_runs(target, n_runs)

    if not runs:
        return {
            "n_runs_retrieved": 0,
            "best_model_name": "N/A",
            "best_auc": 0.0,
            "model_frequency": {},
            "top_params": {},
        }

    model_names = [r.get("model_name", "unknown") for r in runs]
    freq = Counter(model_names)
    best_model = freq.most_common(1)[0][0] if freq else "N/A"
    best_auc = max(r.get("auc", 0) for r in runs)
    top_params = aggregate_best_params(runs)

    return {
        "n_runs_retrieved": len(runs),
        "best_model_name": best_model,
        "best_auc": round(best_auc, 4),
        "model_frequency": dict(freq),
        "top_params": top_params,
    }


def log_rag_summary(target: str, insights: dict):
    """Log un résumé RAG lisible."""
    log.info(f"[RAG] === Insights {target} ===")
    log.info(f"[RAG] Runs récupérées    : {insights['n_runs_retrieved']}")
    log.info(f"[RAG] Meilleur modèle    : {insights['best_model_name']}")
    log.info(f"[RAG] Meilleur AUC hist. : {insights['best_auc']}")
    log.info(f"[RAG] Fréquence modèles  : {insights['model_frequency']}")
