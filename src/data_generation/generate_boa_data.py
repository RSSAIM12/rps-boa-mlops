"""
generate_boa_data.py — Génération de 6000 employés synthétiques BOA
=====================================================================
Ce module est un wrapper autour de init_scripts/seed_data.py,
offrant une interface programmatique pour générer les données
synthétiques et les insérer dans PostgreSQL.

Usage standalone :
    python -m src.data_generation.generate_boa_data

Usage dans le pipeline :
    from src.data_generation.generate_boa_data import generate_all_data
    dataframes = generate_all_data()
"""
import os
import sys
import argparse

# Add the root directory to the Python path to import seed_data from init_scripts
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT_DIR, "init_scripts"))


def generate_all_data(n_employees: int = 6000) -> dict:
    """Generate all synthetic data without inserting into the database.

    Args:
        n_employees: Number of employees to generate.

    Returns:
        A dictionary containing DataFrames/lists for each entity:
        ``employes``, ``absences``, ``evaluations``, ``conges``, ``formations``,
        ``missions``, ``mobilites``, ``diplomes``.
    """
    from seed_data import (
        gen_employes,
        gen_absences,
        gen_evaluations,
        gen_conges,
        gen_formations,
        gen_missions,
        gen_mobilites,
        gen_diplomes,
    )

    # Temporarily override the global N used by seed_data
    import seed_data
    original_n = seed_data.N
    seed_data.N = n_employees

    try:
        emp_rows, _ = gen_employes()
        return {
            "employes": emp_rows,
            "absences": gen_absences(emp_rows),
            "evaluations": gen_evaluations(emp_rows),
            "conges": gen_conges(emp_rows),
            "formations": gen_formations(emp_rows),
            "missions": gen_missions(emp_rows),
            "mobilites": gen_mobilites(emp_rows),
            "diplomes": gen_diplomes(emp_rows),
        }
    finally:
        # Restore original value to avoid side‑effects for later calls
        seed_data.N = original_n


def generate_and_insert(n_employees: int = 6000) -> None:
    """Generate data and insert it directly into PostgreSQL.

    This function delegates to ``seed_data.main`` which already contains the
    insertion logic expected by the pipeline.
    """
    from seed_data import main
    # ``seed_data.main`` respects the global ``N`` variable, so we adjust it
    import seed_data
    original_n = seed_data.N
    seed_data.N = n_employees
    try:
        main()
    finally:
        seed_data.N = original_n


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate synthetic BOA employee data, optionally inserting it into PostgreSQL.")
    parser.add_argument(
        "--employees",
        type=int,
        default=6000,
        help="Number of synthetic employees to generate (default: 6000)")
    parser.add_argument(
        "--insert",
        action="store_true",
        help="If set, generate data and insert it into the database instead of returning it.")
    return parser.parse_args()


def export_to_csv(data: dict, output_dir: str = "generated_data") -> None:
    """Export each dataset in *data* to CSV files in *output_dir*.

    The function attempts to use ``DataFrame.to_csv`` when possible; otherwise it falls back
    to a simple row‑wise CSV writer.
    """
    import pandas as pd
    os.makedirs(output_dir, exist_ok=True)
    for name, df in data.items():
        if hasattr(df, "to_csv"):
            df.to_csv(os.path.join(output_dir, f"{name}.csv"), index=False)
        else:
            with open(os.path.join(output_dir, f"{name}.csv"), "w", encoding="utf-8") as f:
                for row in df:
                    f.write(",".join(map(str, row)) + "\n")

if __name__ == "__main__":
    args = _parse_args()
    if args.insert:
        generate_and_insert(n_employees=args.employees)
    else:
        data = generate_all_data(n_employees=args.employees)
        export_to_csv(data)
        for key, value in data.items():
            try:
                count = len(value)
            except Exception:
                count = "?"
            print(f"{key}: {count} records")
