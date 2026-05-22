"""
test_preprocessing.py — Tests unitaires pour le pipeline de preprocessing RPS BOA
"""

import os
import sys

import numpy as np
import pandas as pd
import pytest

# Ajouter src au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from preprocessing.pipeline import build_features, preprocess


def _make_sample_df(n=100):
    """Crée un DataFrame minimal simulant la master table."""
    np.random.seed(42)
    df = pd.DataFrame(
        {
            "matricule": [f"M{i:05d}" for i in range(n)],
            "nom_naissance": ["TestNom"] * n,
            "prenom": ["TestPrenom"] * n,
            "sexe": np.random.choice(["H", "F"], n),
            "date_naissance": pd.date_range("1970-01-01", periods=n, freq="90D").astype(str),
            "situation_familiale": np.random.choice(["Marié", "Célibataire"], n),
            "nb_enfants": np.random.randint(0, 4, n),
            "niveau_etudes": np.random.choice(["Bac", "Bac+2", "Bac+3", "Bac+5"], n),
            "identifiant_emploi": ["CCPRO"] * n,
            "poste": ["Conseiller"] * n,
            "unite_organisat": np.random.choice(["Réseau Commercial", "Direction Financière"], n),
            "niveau_pole": ["Pôle Commercial"] * n,
            "niveau_direction": ["Direction Réseau"] * n,
            "id_departement": np.random.choice(["DEPT001", "DEPT002"], n),
            "ville_residence": np.random.choice(["Casablanca", "Rabat"], n),
            "type_contrat": np.random.choice(["CDI", "CDD"], n),
            "qualification": np.random.choice(["CL4", "CL5", "CAD"], n),
            "classification": np.random.choice(["CADRES", "GRADES"], n),
            "echelon": np.random.randint(0, 8, n),
            "date_entree": pd.date_range("2000-01-01", periods=n, freq="30D").astype(str),
            "anciennete_ans": np.random.uniform(1, 30, n).round(2),
            "salaire_brut_mad": np.random.randint(8000, 40000, n),
            "date_sortie_adm": [None] * n,
            "mot_situation_sortie": [None] * n,
            "attrition": np.random.choice([0, 0, 0, 0, 1], n),
            "attrition_psy": np.random.choice([0, 0, 0, 0, 0, 0, 0, 0, 0, 1], n),
            "annee_depart": [None] * n,
            # Colonnes agrégées (simulées)
            "ab_nb_total": np.random.randint(0, 20, n),
            "ab_jours_total": np.random.randint(0, 60, n),
            "ab_duree_moy": np.random.uniform(0, 10, n).round(2),
            "ab_nb_retards": np.random.randint(0, 15, n),
            "ab_nb_cert_psy": np.random.choice([0, 0, 0, 0, 1, 2], n),
            "ab_pct_mdp": np.random.uniform(0, 0.5, n).round(3),
            "ab_pct_irr": np.random.uniform(0, 0.3, n).round(3),
            "ab_pente_temporelle": np.random.uniform(-2, 5, n).round(3),
            "ev_auto_moy": np.random.uniform(2, 5, n).round(1),
            "ev_note_n1_moy": np.random.uniform(1.5, 5, n).round(1),
            "ev_note_n2_moy": np.random.uniform(2, 5, n).round(1),
            "ev_ecart_moy": np.random.uniform(-1, 2, n).round(2),
            "ev_note_n1_std": np.random.uniform(0, 1, n).round(2),
            "ev_pente_note": np.random.uniform(-1, 1, n).round(3),
            "ev_note_last": np.random.uniform(2, 5, n).round(1),
            "cg_solde_moy": np.random.uniform(5, 50, n).round(1),
            "cg_solde_min": np.random.randint(0, 30, n),
            "cg_solde_max": np.random.randint(10, 80, n),
            "cg_pente_solde": np.random.uniform(-5, 5, n).round(2),
            "form_nb": np.random.randint(0, 10, n),
            "form_heures": np.random.randint(0, 100, n),
            "form_categories": np.random.randint(0, 5, n),
            "form_absent": np.random.randint(0, 3, n),
            "mis_nb": np.random.randint(0, 8, n),
            "mis_montant": np.random.randint(0, 50000, n),
            "mob_nb": np.random.randint(0, 4, n),
        }
    )
    return df


class TestBuildFeatures:
    """Tests pour la fonction build_features."""

    def test_returns_dataframe(self):
        df = _make_sample_df()
        result = build_features(df)
        assert isinstance(result, pd.DataFrame)

    def test_creates_stress_score(self):
        df = _make_sample_df()
        result = build_features(df)
        assert "feat_stress_score" in result.columns
        assert result["feat_stress_score"].min() >= 0
        assert result["feat_stress_score"].max() <= 100

    def test_creates_desengagement(self):
        df = _make_sample_df()
        result = build_features(df)
        assert "feat_desengagement" in result.columns

    def test_creates_instabilite(self):
        df = _make_sample_df()
        result = build_features(df)
        assert "feat_instabilite" in result.columns

    def test_creates_degradation(self):
        df = _make_sample_df()
        result = build_features(df)
        assert "feat_degradation" in result.columns

    def test_creates_flag_features(self):
        df = _make_sample_df()
        result = build_features(df)
        assert "feat_flag_cert_psy" in result.columns
        assert "feat_flag_retard" in result.columns
        assert "feat_surestimation" in result.columns
        # Flags should be binary
        assert set(result["feat_flag_cert_psy"].unique()).issubset({0, 1})

    def test_creates_salary_per_seniority(self):
        df = _make_sample_df()
        result = build_features(df)
        assert "feat_salaire_par_anc" in result.columns

    def test_creates_tranches(self):
        df = _make_sample_df()
        result = build_features(df)
        assert "classe_salaire" in result.columns
        assert "tranche_anc" in result.columns
        assert "tranche_age" in result.columns

    def test_no_missing_original_columns(self):
        """build_features ne doit pas supprimer de colonnes originales."""
        df = _make_sample_df()
        orig_cols = set(df.columns)
        result = build_features(df)
        # Toutes les colonnes originales doivent encore être présentes
        for col in orig_cols:
            assert col in result.columns, f"Colonne {col} manquante après build_features"

    def test_preserves_row_count(self):
        df = _make_sample_df(50)
        result = build_features(df)
        assert len(result) == 50


class TestPreprocess:
    """Tests pour la fonction preprocess."""

    def test_fit_mode(self):
        df = _make_sample_df()
        X, y_att, y_psy, artifacts = preprocess(df, fit=True)
        assert isinstance(X, pd.DataFrame)
        assert y_att is not None
        assert y_psy is not None
        assert isinstance(artifacts, dict)

    def test_output_shapes(self):
        df = _make_sample_df(100)
        X, y_att, y_psy, artifacts = preprocess(df, fit=True)
        assert len(X) == 100
        assert len(y_att) == 100
        assert len(y_psy) == 100

    def test_no_target_cols_in_features(self):
        """Les cibles ne doivent pas apparaître dans X."""
        df = _make_sample_df()
        X, _, _, _ = preprocess(df, fit=True)
        assert "attrition" not in X.columns
        assert "attrition_psy" not in X.columns

    def test_no_identifier_cols_in_features(self):
        """Les identifiants ne doivent pas apparaître dans X."""
        df = _make_sample_df()
        X, _, _, _ = preprocess(df, fit=True)
        assert "matricule" not in X.columns
        assert "nom_naissance" not in X.columns
        assert "prenom" not in X.columns

    def test_artifacts_contain_required_keys(self):
        df = _make_sample_df()
        _, _, _, artifacts = preprocess(df, fit=True)
        assert "imp_num" in artifacts
        assert "imp_cat" in artifacts
        assert "label_encs" in artifacts
        assert "scaler" in artifacts
        assert "feature_names" in artifacts

    def test_transform_mode(self):
        """Le mode transform doit produire les mêmes colonnes que le mode fit."""
        df = _make_sample_df(200)
        X_fit, _, _, artifacts = preprocess(df.iloc[:100], fit=True)
        X_transform, _, _, _ = preprocess(df.iloc[100:], fit=False, artifacts=artifacts)
        assert list(X_fit.columns) == list(X_transform.columns)

    def test_no_nan_after_preprocess(self):
        df = _make_sample_df()
        X, _, _, _ = preprocess(df, fit=True)
        assert X.isna().sum().sum() == 0, "Il ne devrait pas y avoir de NaN après preprocessing"

    def test_all_numeric_after_preprocess(self):
        df = _make_sample_df()
        X, _, _, _ = preprocess(df, fit=True)
        for col in X.columns:
            assert pd.api.types.is_numeric_dtype(X[col]), f"Colonne {col} non numérique"

    def test_targets_are_binary(self):
        df = _make_sample_df()
        _, y_att, y_psy, _ = preprocess(df, fit=True)
        assert set(y_att.unique()).issubset({0, 1})
        assert set(y_psy.unique()).issubset({0, 1})


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
