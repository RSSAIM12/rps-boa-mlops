# -*- coding: utf-8 -*-
"""
generer_mensuel_hr.py — Fichier d'import MENSUEL pour les EMPLOYÉS EXISTANTS
===========================================================================
Contrairement à generer_import_hr.py (qui crée de NOUVEAUX employés fictifs),
ce script lit les MATRICULES RÉELS déjà présents dans la base PostgreSQL
(employés actifs) et génère, POUR CES MÊMES EMPLOYÉS, des données fraîches
du mois courant (pointage, absences, congés).

Résultat : un .xlsx importable via la page « Import HR » qui met à jour les
données du mois → après passage du pipeline sur le cycle correspondant, le
dashboard reflète le mois en question.

Feuilles générées :
  - employes  : ré-export à l'identique des employés actifs (UPSERT sans risque)
  - pointage  : heures sup du mois (annee/mois)
  - absences  : absences du mois
  - conges    : solde de congés de l'année

Prérequis : PostgreSQL accessible (mêmes variables que etl_hr/.env).
Si lancé hors Docker et que la connexion échoue, définir POSTGRES_HOST_LOCAL=localhost
(et vérifier que le port 5432 est exposé par docker-compose).
"""

import sys

import numpy as np
import pandas as pd

from etl_hr import db

SEED = 606
rng = np.random.default_rng(SEED)

# ─── CONFIG ──────────────────────────────────────────────────────────────────
ANNEE = 2026
MOIS = 6  # mois 6 = juin
OUTPUT = f"HR_MENSUEL_{ANNEE}-{MOIS:02d}.xlsx"
PART_TENDUS = 0.12  # ~12 % d'employés en surcharge (signal réaliste)

MOTIFS_ABS = {
    "MAL": "Maladie Normale",
    "MAN": "Maladie non invalidante",
    "RET": "Retard",
    "CPN": "Congé Payé",
    "REC": "Récupération",
}

# Colonnes employés ré-exportées telles quelles (sous-ensemble importable, sans
# toucher aux colonnes techniques : attrition, predictions, created_at, ...)
EMP_COLS = [
    "matricule",
    "nom_naissance",
    "prenom",
    "sexe",
    "date_naissance",
    "situation_familiale",
    "nb_enfants",
    "niveau_etudes",
    "identifiant_emploi",
    "poste",
    "unite_organisat",
    "niveau_pole",
    "niveau_direction",
    "id_departement",
    "hier_pole",
    "hier_direction",
    "hier_departement",
    "hier_division",
    "hier_service",
    "hier_type_uo",
    "hier_reseau_siege",
    "ville_residence",
    "type_contrat",
    "qualification",
    "classification",
    "echelon",
    "date_entree",
    "anciennete_ans",
    "salaire_brut_mad",
]


def jour():
    return int(rng.integers(1, 29))


def lire_employes_actifs():
    """Lit les employés ACTIFS réels depuis PostgreSQL."""
    eng = db.get_engine()
    cols = ", ".join(EMP_COLS)
    sql = f"SELECT {cols} FROM employes WHERE COALESCE(attrition, 0) = 0"
    df = pd.read_sql(sql, eng)
    # Dates -> chaînes AAAA-MM-JJ (sûr pour ré-import)
    for c in ("date_naissance", "date_entree"):
        if c in df.columns:
            df[c] = pd.to_datetime(df[c], errors="coerce").dt.strftime("%Y-%m-%d")
    return df


def gen_pointage(emp):
    n = len(emp)
    tendus = rng.random(n) < PART_TENDUS
    hsup = np.where(tendus, rng.uniform(22, 48, n), rng.uniform(0, 14, n)).round(1)
    return (
        pd.DataFrame(
            {
                "matricule": emp["matricule"].values,
                "annee": ANNEE,
                "mois": MOIS,
                "nb_heures_sup": hsup,
                "nb_jours_travailles": rng.integers(18, 23, n),
            }
        ),
        tendus,
    )


def gen_absences(emp, tendus):
    L = []
    for (_, e), tendu in zip(emp.iterrows(), tendus):
        uo = e.get("unite_organisat")
        ide = e.get("identifiant_emploi")
        if tendu:
            for _ in range(int(rng.integers(1, 4))):  # maladies + certificats
                code = rng.choice(["MAL", "MAN"], p=[0.5, 0.5])
                psy = rng.random() < 0.5
                L.append(
                    _abs(
                        e["matricule"],
                        uo,
                        ide,
                        code,
                        int(rng.integers(1, 6)),
                        "Certificat Psychiatrique" if psy else "Certificat Médical",
                        cert_psy=1 if psy else 0,
                    )
                )
            for _ in range(int(rng.integers(1, 4))):  # retards
                L.append(_abs(e["matricule"], uo, ide, "RET", 0, "", nb_ret=int(rng.integers(2, 6))))
        else:
            for _ in range(int(rng.integers(0, 2))):
                code = rng.choice(["CPN", "REC", "RET", "MAL"])
                L.append(_abs(e["matricule"], uo, ide, code, int(rng.integers(0, 3)), ""))
    return pd.DataFrame(L)


def _abs(mat, uo, ide, code, jours, just, cert_psy=0, nb_ret=0):
    dd = f"{ANNEE:04d}-{MOIS:02d}-{jour():02d}"
    return {
        "matricule": mat,
        "date_debut": dd,
        "date_fin": dd,
        "motif_absence": MOTIFS_ABS.get(code, code),
        "motif_code": code,
        "nombre_jours": int(jours),
        "type_justificatif": just,
        "retard_matin": 1 if code == "RET" else 0,
        "nb_retards_mois": int(nb_ret),
        "cert_psy": int(cert_psy),
        "annee": ANNEE,
        "unite_organisat": uo,
        "identifiant_emploi": ide,
    }


def gen_conges(emp, tendus):
    n = len(emp)
    solde = np.where(tendus, rng.integers(0, 5, n), rng.integers(6, 26, n))
    return pd.DataFrame(
        {
            "matricule": emp["matricule"].values,
            "annee": ANNEE,
            "droits_restants_n": solde,
            "total_solde": solde,
        }
    )


def main():
    print(f"[1] Lecture des employés actifs depuis PostgreSQL…")
    try:
        emp = lire_employes_actifs()
    except Exception as e:
        print(f"❌ Connexion / lecture DB impossible : {e}")
        print("   → Vérifie que PostgreSQL tourne (docker compose up -d)")
        print("   → Hors Docker : POSTGRES_HOST_LOCAL=localhost et port 5432 exposé")
        sys.exit(1)

    if emp.empty:
        print("❌ Aucun employé actif trouvé dans la base.")
        sys.exit(1)
    print(f"    → {len(emp)} employés actifs lus (mêmes matricules réels)")

    print(f"[2] Génération des données du mois {ANNEE}-{MOIS:02d}…")
    pointage, tendus = gen_pointage(emp)
    absences = gen_absences(emp, tendus)
    conges = gen_conges(emp, tendus)

    sheets = {
        "employes": emp,  # ré-export à l'identique (UPSERT sans risque)
        "pointage": pointage,
        "absences": absences,
        "conges": conges,
    }

    with pd.ExcelWriter(OUTPUT, engine="openpyxl") as w:
        for name, dfx in sheets.items():
            dfx.to_excel(w, sheet_name=name, index=False)

    print("\n" + "=" * 56)
    print(f"  Fichier généré : {OUTPUT}")
    for name, dfx in sheets.items():
        print(f"    - {name:<10}: {len(dfx):>6} lignes")
    print(f"  (dont ~{int(tendus.sum())} employés en surcharge — signal)")
    print("=" * 56)
    print("  Importez-le via le dashboard → page « Import HR ».")
    print("  ⚠️ Importez UNE SEULE FOIS (sinon doublons pointage/absences).")


if __name__ == "__main__":
    main()
