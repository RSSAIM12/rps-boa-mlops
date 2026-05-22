import pickle

with open("models_from_colab/preprocessing_artifacts.pkl", "rb") as f:
    artifacts = pickle.load(f)

print("Label encoders keys:", list(artifacts.get("label_encoders", {}).keys()))
print(
    "Imputer num features_names_in_:",
    artifacts["imputer_num"].feature_names_in_ if hasattr(artifacts["imputer_num"], "feature_names_in_") else "N/A",
)
print(
    "Scaler attrition features_names_in_:",
    (
        artifacts["scaler_attrition"].feature_names_in_
        if hasattr(artifacts["scaler_attrition"], "feature_names_in_")
        else "N/A"
    ),
)
