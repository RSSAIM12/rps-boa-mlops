import pickle
with open("models_from_colab/preprocessing_artifacts.pkl", "rb") as f:
    artifacts = pickle.load(f)

print("imp_cat keys/features:")
if hasattr(artifacts.get("imputer_cat", None), "feature_names_in_"):
    print(artifacts["imputer_cat"].feature_names_in_)
else:
    print("No feature names in imp_cat")
    
if hasattr(artifacts.get("imputer_num", None), "feature_names_in_"):
    print(artifacts["imputer_num"].feature_names_in_)
else:
    print("No feature names in imp_num")
