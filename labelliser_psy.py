# -*- coding: utf-8 -*-
"""
labelliser_psy.py — Labellisation des départs psychosociaux (weak supervision)
================================================================================
Script INDÉPENDANT (ne modifie aucun autre fichier du projet).

Objectif :
    Les données indiquent si un collaborateur est parti (attrition=1) et son
    motif administratif, mais PAS si le départ est d'origine psychosociale.
    Ce script DÉRIVE la cible Attrition_PSY par une ANALYSE des signaux
    comportementaux observés sur la période précédant le départ, selon une
    règle (labeling function) ancrée dans les modèles cliniques.

Règle de labellisation (faisceau de signaux) :
    Un départ est labellisé PSYCHOSOCIAL si, durant la fenêtre pré-départ :
      - au moins 1 certificat psychiatrique (cert_psy >= 1)  ET
      - signaux comportementaux élevés : absences maladie (MAL/MAN/MAI)
        et/ou retards matinaux au-dessus d'un seuil.

Sortie :
    - un résumé à l'écran (nombre de départs PSY vs neutres, taux par année) ;
    - un fichier CSV "labels_psy_resultat.csv" (transparent et vérifiable) ;
    - option --update pour écrire le résultat dans la colonne attrition_psy
      (DÉSACTIVÉE par défaut — n'altère rien sans votre accord explicite).

Usage :
    python labelliser_psy.py
    python labelliser_psy.py --update      # écrit le label dans la BD
"""

import argparse
import os

import pandas as pd
import psycopg2

# ── Codes du référentiel HR Access ───────────────────────────────────────────
CODES_MALADIE = ("MAL", "MAN", "MAI")  # Maladie Normale / non invalidante / Invalidante

# ── Seuils de la règle (ajustables) ──────────────────────────────────────────
SEUIL_CERT_PSY = 1  # au moins 1 certificat psychiatrique
SEUIL_ABS_MAL = 3  # >= 3 absences pour maladie sur la fenêtre
SEUIL_RETARDS = 4  # >= 4 retards matinaux sur la fenêtre


def get_connection():
    """Connexion PostgreSQL (mêmes variables d'environnement que le projet)."""
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "rps_db"),
        user=os.getenv("POSTGRES_USER", "rps_user"),
        password=os.getenv("POSTGRES_PASSWORD", "rps_secure_2024"),
    )


def charger_donnees(conn):
    """Charge les employés partis + l'agrégat de leurs signaux pré-départ."""
    # 1) Tous les collaborateurs PARTIS (à labelliser)
    emp = pd.read_sql(
        "SELECT matricule, annee_depart, mot_situation_sortie "
        "FROM employes WHERE attrition = 1 AND annee_depart IS NOT NULL",
        conn,
    )

    # 2) Signaux comportementaux sur la fenêtre pré-départ (année de départ et la précédente)
    signaux = pd.read_sql(
        f"""
        SELECT a.matricule,
               SUM(a.cert_psy)                                              AS nb_cert_psy,
               SUM(CASE WHEN a.motif_code IN {CODES_MALADIE} THEN 1 ELSE 0 END) AS nb_abs_maladie,
               SUM(COALESCE(a.nb_retards_mois, 0))                          AS nb_retards
        FROM absences a
        JOIN employes e ON e.matricule = a.matricule
        WHERE e.annee_depart IS NOT NULL
          AND a.annee >= e.annee_depart - 1
        GROUP BY a.matricule
        """,
        conn,
    )

    df = emp.merge(signaux, on="matricule", how="left").fillna(0)
    for c in ("nb_cert_psy", "nb_abs_maladie", "nb_retards"):
        df[c] = df[c].astype(int)
    return df


def appliquer_regle(df):
    """Labeling function : dérive Attrition_PSY à partir du faisceau de signaux."""
    df["Attrition_PSY"] = (
        (df["nb_cert_psy"] >= SEUIL_CERT_PSY)
        & ((df["nb_abs_maladie"] >= SEUIL_ABS_MAL) | (df["nb_retards"] >= SEUIL_RETARDS))
    ).astype(int)
    return df


def afficher_resume(df):
    print("\n" + "=" * 60)
    print("  RÉSULTAT DE LA LABELLISATION (départs psychosociaux)")
    print("=" * 60)
    n = len(df)
    n_psy = int(df["Attrition_PSY"].sum())
    print(f"  Départs analysés       : {n}")
    print(f"  Départs PSYCHOSOCIAUX   : {n_psy}  ({100*n_psy/max(n,1):.1f} %)")
    print(f"  Départs neutres         : {n - n_psy}")
    print("\n  Évolution par année :")
    tab = (
        df.groupby("annee_depart")
        .agg(departs_totaux=("matricule", "count"), departs_psy=("Attrition_PSY", "sum"))
        .reset_index()
    )
    tab["taux_psy_%"] = (100 * tab["departs_psy"] / tab["departs_totaux"]).round(1)
    print(tab.to_string(index=False))
    print("=" * 60)


def mettre_a_jour_bd(conn, df):
    """(Optionnel) Écrit le label dérivé dans la colonne attrition_psy."""
    cur = conn.cursor()
    for _, r in df.iterrows():
        cur.execute(
            "UPDATE employes SET attrition_psy = %s WHERE matricule = %s",
            (int(r["Attrition_PSY"]), r["matricule"]),
        )
    conn.commit()
    cur.close()
    print(f"  [BD] {len(df)} labels Attrition_PSY mis à jour dans la table employes.")


def main():
    parser = argparse.ArgumentParser(description="Labellisation des départs psychosociaux")
    parser.add_argument("--update", action="store_true", help="Écrit le label dérivé dans la colonne attrition_psy")
    args = parser.parse_args()

    conn = get_connection()
    df = charger_donnees(conn)
    df = appliquer_regle(df)

    afficher_resume(df)

    out = "labels_psy_resultat.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"\n  Résultat détaillé exporté → {out}")

    if args.update:
        mettre_a_jour_bd(conn, df)
    else:
        print("  (Astuce : ajoutez --update pour écrire le label dans la base.)")

    conn.close()


if __name__ == "__main__":
    main()
