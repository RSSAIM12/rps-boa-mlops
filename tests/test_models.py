"""
test_models.py — Tests unitaires pour le module d'entraînement et de prédiction RPS BOA
"""

import os
import sys

import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import RandomForestClassifier

# Ajouter src au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from models.predict import get_department_stats, get_high_risk_employees, predict_employees, score_to_niveau
from models.train import build_catalog, evaluate_model, ks_stat, youden_threshold


def _make_binary_data(n=200, pos_rate=0.2, seed=42):
    """Crée des données binaires synthétiques pour les tests ML."""
    np.random.seed(seed)
    n_features = 10
    X = pd.DataFrame(np.random.randn(n, n_features), columns=[f"feat_{i}" for i in range(n_features)])
    y = pd.Series(np.random.choice([0, 1], size=n, p=[1 - pos_rate, pos_rate]))
    return X, y


def _train_simple_model(X, y):
    """Entraîne un modèle simple pour les tests."""
    model = RandomForestClassifier(n_estimators=10, random_state=42)
    model.fit(X, y)
    return model


# ═══════════════════════════════════════════════════════════
# Tests train.py
# ═══════════════════════════════════════════════════════════


class TestYoudenThreshold:
    """Tests pour youden_threshold."""

    def test_returns_float(self):
        y_true = np.array([0, 0, 1, 1, 0, 1])
        y_prob = np.array([0.1, 0.2, 0.8, 0.9, 0.3, 0.7])
        thr = youden_threshold(y_true, y_prob)
        assert isinstance(thr, float)

    def test_threshold_in_valid_range(self):
        y_true = np.array([0, 0, 0, 1, 1, 1])
        y_prob = np.array([0.1, 0.2, 0.3, 0.7, 0.8, 0.9])
        thr = youden_threshold(y_true, y_prob)
        assert 0.0 <= thr <= 1.0


class TestKsStat:
    """Tests pour ks_stat."""

    def test_returns_float(self):
        y_true = np.array([0, 0, 1, 1])
        y_prob = np.array([0.1, 0.3, 0.7, 0.9])
        result = ks_stat(y_true, y_prob)
        assert isinstance(result, float)

    def test_perfect_separation(self):
        y_true = np.array([0, 0, 0, 1, 1, 1])
        y_prob = np.array([0.0, 0.1, 0.2, 0.8, 0.9, 1.0])
        result = ks_stat(y_true, y_prob)
        assert result > 0.8  # Quasi-parfaite séparation

    def test_ks_between_0_and_1(self):
        y_true = np.random.choice([0, 1], 100)
        y_prob = np.random.rand(100)
        result = ks_stat(y_true, y_prob)
        assert 0.0 <= result <= 1.0


class TestEvaluateModel:
    """Tests pour evaluate_model."""

    def test_returns_dict_with_required_metrics(self):
        X, y = _make_binary_data()
        model = _train_simple_model(X, y)
        metrics = evaluate_model(model, X, y)

        required_keys = {"auc_roc", "ap", "f1", "precision", "recall", "mcc", "ks", "brier", "threshold"}
        assert required_keys.issubset(set(metrics.keys()))

    def test_metrics_are_floats(self):
        X, y = _make_binary_data()
        model = _train_simple_model(X, y)
        metrics = evaluate_model(model, X, y)

        for key, value in metrics.items():
            assert isinstance(value, float), f"Metric {key} n'est pas float: {type(value)}"

    def test_auc_above_random(self):
        """Un modèle entraîné devrait faire mieux que le hasard (AUC > 0.5)."""
        X, y = _make_binary_data(500, pos_rate=0.3)
        model = _train_simple_model(X, y)
        metrics = evaluate_model(model, X, y)
        # Sur les données d'entraînement, l'AUC devrait être élevée
        assert metrics["auc_roc"] > 0.5


class TestBuildCatalog:
    """Tests pour build_catalog."""

    def test_returns_dict(self):
        catalog = build_catalog(scale_pw=3.0)
        assert isinstance(catalog, dict)

    def test_contains_base_models(self):
        catalog = build_catalog(scale_pw=3.0)
        assert "LogisticReg" in catalog
        assert "RandomForest" in catalog
        assert "DecisionTree" in catalog

    def test_each_model_has_m_and_p(self):
        catalog = build_catalog(scale_pw=3.0)
        for name, cfg in catalog.items():
            assert "m" in cfg, f"Modèle {name} n'a pas de clé 'm'"
            assert "p" in cfg, f"Modèle {name} n'a pas de clé 'p'"

    def test_rag_warmstart_enriches_grid(self):
        rag_params = [
            {"model_name": "RandomForest", "params": {"n_estimators": "300"}, "auc": 0.85},
        ]
        catalog = build_catalog(scale_pw=3.0, rag_params=rag_params)
        # 300 devrait avoir été ajouté à la grille
        assert 300 in catalog["RandomForest"]["p"]["n_estimators"]


# ═══════════════════════════════════════════════════════════
# Tests predict.py
# ═══════════════════════════════════════════════════════════


class TestScoreToNiveau:
    """Tests pour score_to_niveau."""

    def test_critique(self):
        assert score_to_niveau(0.85) == "Critique"
        assert score_to_niveau(0.80) == "Critique"

    def test_eleve(self):
        assert score_to_niveau(0.65) == "Élevé"
        assert score_to_niveau(0.60) == "Élevé"

    def test_modere(self):
        assert score_to_niveau(0.45) == "Modéré"
        assert score_to_niveau(0.40) == "Modéré"

    def test_faible(self):
        assert score_to_niveau(0.25) == "Faible"
        assert score_to_niveau(0.20) == "Faible"

    def test_tres_faible(self):
        assert score_to_niveau(0.10) == "Très Faible"
        assert score_to_niveau(0.0) == "Très Faible"


class TestPredictEmployees:
    """Tests pour predict_employees."""

    def test_returns_dataframe(self):
        X, y = _make_binary_data(50)
        model = _train_simple_model(X, y)
        df_meta = pd.DataFrame(
            {
                "matricule": [f"M{i:05d}" for i in range(50)],
                "prenom": ["Test"] * 50,
                "nom_naissance": ["Nom"] * 50,
                "poste": ["Poste"] * 50,
                "unite_organisat": ["Dept"] * 50,
            }
        )
        result = predict_employees(model, model, X, df_meta)
        assert isinstance(result, pd.DataFrame)

    def test_output_columns(self):
        X, y = _make_binary_data(30)
        model = _train_simple_model(X, y)
        df_meta = pd.DataFrame(
            {
                "matricule": [f"M{i:05d}" for i in range(30)],
                "prenom": ["Test"] * 30,
                "nom_naissance": ["Nom"] * 30,
                "poste": ["Poste"] * 30,
                "unite_organisat": ["Dept"] * 30,
            }
        )
        result = predict_employees(model, model, X, df_meta)
        assert "score_attrition" in result.columns
        assert "score_psy" in result.columns
        assert "prediction_attrition" in result.columns
        assert "prediction_psy" in result.columns
        assert "niveau_risque" in result.columns
        assert "matricule" in result.columns

    def test_scores_in_range(self):
        X, y = _make_binary_data(50)
        model = _train_simple_model(X, y)
        df_meta = pd.DataFrame({"matricule": [f"M{i:05d}" for i in range(50)]})
        result = predict_employees(model, model, X, df_meta)
        assert result["score_attrition"].between(0, 1).all()
        assert result["score_psy"].between(0, 1).all()


class TestGetHighRiskEmployees:
    """Tests pour get_high_risk_employees."""

    def test_filters_correctly(self):
        df = pd.DataFrame(
            {
                "matricule": ["M1", "M2", "M3", "M4"],
                "score_psy": [0.9, 0.3, 0.7, 0.1],
            }
        )
        result = get_high_risk_employees(df, min_score=0.6)
        assert len(result) == 2
        assert "M1" in result["matricule"].values
        assert "M3" in result["matricule"].values

    def test_sorted_descending(self):
        df = pd.DataFrame(
            {
                "matricule": ["M1", "M2", "M3"],
                "score_psy": [0.7, 0.9, 0.8],
            }
        )
        result = get_high_risk_employees(df, min_score=0.6)
        assert result.iloc[0]["matricule"] == "M2"

    def test_empty_when_no_risk(self):
        df = pd.DataFrame(
            {
                "matricule": ["M1", "M2"],
                "score_psy": [0.1, 0.2],
            }
        )
        result = get_high_risk_employees(df, min_score=0.6)
        assert len(result) == 0


class TestGetDepartmentStats:
    """Tests pour get_department_stats."""

    def test_returns_correct_structure(self):
        df_pred = pd.DataFrame(
            {
                "matricule": ["M1", "M2", "M3"],
                "score_psy": [0.9, 0.3, 0.7],
                "score_attrition": [0.5, 0.2, 0.4],
                "prediction_psy": [1, 0, 1],
            }
        )
        df_meta = pd.DataFrame(
            {
                "matricule": ["M1", "M2", "M3"],
                "unite_organisat": ["Dept A", "Dept A", "Dept B"],
                "niveau_pole": ["Pôle 1", "Pôle 1", "Pôle 2"],
            }
        )
        result = get_department_stats(df_pred, df_meta)
        assert "unite_organisat" in result.columns
        assert "nb_employes" in result.columns
        assert "pct_haut_risque" in result.columns

    def test_aggregation_is_correct(self):
        df_pred = pd.DataFrame(
            {
                "matricule": ["M1", "M2"],
                "score_psy": [0.8, 0.2],
                "score_attrition": [0.5, 0.3],
                "prediction_psy": [1, 0],
            }
        )
        df_meta = pd.DataFrame(
            {
                "matricule": ["M1", "M2"],
                "unite_organisat": ["Dept A", "Dept A"],
                "niveau_pole": ["Pôle 1", "Pôle 1"],
            }
        )
        result = get_department_stats(df_pred, df_meta)
        assert result.iloc[0]["nb_employes"] == 2
        assert result.iloc[0]["nb_haut_risque"] == 1
        assert result.iloc[0]["pct_haut_risque"] == 50.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
