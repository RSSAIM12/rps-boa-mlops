import os
import sys

# Standard paths in Airflow container
sys.path.append('/opt/airflow')

from dags.utils.mlflow_utils import get_production_model

def check():
    print("Checking Attrition...")
    m, r = get_production_model("Attrition")
    print(f"Model: {m}")
    if hasattr(m, "feature_names_in_"):
        print(f"Features: {list(m.feature_names_in_)}")
    
    print("\nChecking PSY...")
    m, r = get_production_model("Attrition_PSY")
    print(f"Model: {m}")
    if hasattr(m, "feature_names_in_"):
        print(f"Features: {list(m.feature_names_in_)}")

if __name__ == "__main__":
    check()
