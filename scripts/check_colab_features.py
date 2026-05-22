import pickle

with open('colab_features_dump.txt', 'w', encoding='utf-8') as out:
    with open('models_from_colab/modele_attrition.pkl', 'rb') as f:
        attrition = pickle.load(f)

    out.write("Attrition model keys: " + str(attrition.keys()) + "\n")
    if 'model' in attrition:
        model = attrition['model']
        if hasattr(model, 'feature_names_in_'):
            out.write("Attrition feature_names_in_ (len={}):\n".format(len(model.feature_names_in_)))
            out.write(str(list(model.feature_names_in_)) + "\n")
        else:
            out.write("No feature_names_in_ found on Attrition model\n")

    try:
        with open('models_from_colab/preprocessing_artifacts.pkl', 'rb') as f:
            artifacts = pickle.load(f)
        out.write("\nArtifacts keys: " + str(artifacts.keys()) + "\n")
        if 'feature_names' in artifacts:
            out.write("Feature names in artifacts:\n")
            out.write(str(artifacts['feature_names']) + "\n")
    except Exception as e:
        out.write("Error loading artifacts: " + str(e) + "\n")
