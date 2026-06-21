# -*- coding: utf-8 -*-
"""
generer_data_hr.py — Générateur de données au FORMAT RÉEL HR Access (BOA)
=========================================================================
Produit un fichier Excel multi-feuilles reproduisant la structure des
exports HR Access, en utilisant les RÉFÉRENTIELS RÉELS de Bank of Africa :
  - codes des motifs d'absence (MAL, MAN, MAI, RET, ALL, MDP, ...)
  - grades / qualifications (CL2-CL7, DIA, DIR, EMP, EMS, SDI, DG, DGA, ...)
  - fonctions (ZEmploi -> libellé)
  - types d'unité organisationnelle + Siège/Réseau
  - motifs de départ (Démission, Retraite, Mobilité Groupe, ...)

Un SIGNAL psychosocial latent est intégré (certains partants présentent,
avant leur départ, plus d'absences maladie + certificats psychiatriques +
retards). L'ÉTIQUETTE n'est PAS fournie : elle sera dérivée ensuite par
votre propre analyse (labellisation / weak supervision).

Sortie : HR_DATA_REELLE.xlsx  (feuilles : employes, absences, departs)
"""

import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

# =====================================================================
# RÉFÉRENTIELS RÉELS BOA
# =====================================================================

# Grades / qualifications (code -> libellé)
GRADES = {
    "EMS": "Employé Stagiaire",
    "EMP": "Employé",
    "CL2": "Chef de section",
    "CL3": "Sous chef de service",
    "CL4": "Chef de service adjoint",
    "CL5": "Chef de service",
    "CL6": "Fondé de Pouvoirs CL6",
    "CL7": "Fondé de Pouvoirs CL7",
    "SDI": "Sous Directeur",
    "DIA": "Directeur Adjoint",
    "DIR": "Directeur",
    "DGA": "Directeur Général Adjoint",
    "DG": "Directeur Général",
}
# probabilités (pyramide : bcp d'employés, peu de directeurs)
GRADE_CODES = list(GRADES.keys())
GRADE_PROBS = [0.10, 0.34, 0.14, 0.12, 0.09, 0.07, 0.05, 0.04, 0.02, 0.015, 0.01, 0.004, 0.001]

# Fonctions (échantillon représentatif — extensible avec la liste complète)
FONCTIONS = [
    "Conseiller de Clientèle Particuliers",
    "Conseiller de Clientèle Professionnelle et TPE",
    "Chargé d'Affaires Entreprises",
    "Directeur d'agence Citadine",
    "Directeur d'agence Contact",
    "Caissier Central",
    "Guichetier / Arrière Guichet",
    "Chargé d'Appui Commercial",
    "Analyste Crédit",
    "Analyste Risques Opérationnels",
    "Analyste Data & Analytics - Finance",
    "Gestionnaire Paie",
    "Gestionnaire Assiduité et Congés",
    "Chargé de recrutement",
    "Comptable",
    "Contrôleur Agence",
    "Chargé de Recouvrement",
    "Assistante",
    "Chef de Projet SI",
    "Responsable Marketing PME",
    "Conseiller Clientèle à Distance",
    "Chargé de Dossiers",
    "Agent Back Office",
    "Animateur Commercial Part / Pro",
]

# Types d'unité organisationnelle (code -> (libellé, Siège/Réseau))
TYPES_UO = {
    "AGS": ("Agence Satellite", "Reseau"),
    "BRA": ("Branche", "Reseau"),
    "CIT": ("Citadine", "Reseau"),
    "CON": ("Contact", "Reseau"),
    "ETD": ("Etendard", "Reseau"),
    "CFB": ("Centre D'Affaires B", "Reseau"),
    "DIG": ("Direction Générale", "Siege"),
    "DIR": ("Direction de niveau 1", "Siege"),
    "DIV": ("Division", "Siege"),
    "DPT": ("Département", "Siege"),
    "POL": ("Pôle", "Siege"),
    "SER": ("Service", "Siege"),
}
UO_CODES = list(TYPES_UO.keys())

POLES = [
    "Souss Massa Provinces du Sud",
    "Corporate & Investment Banking",
    "Fonctions Groupe/COO",
    "Groupe Bank Of Africa",
    "Grand Casablanca",
    "Régions Maroc",
    "Retail & Réseau",
]

# Motifs d'absence (code -> libellé)  [référentiel réel]
MOTIFS_ABSENCE = {
    "MAL": "Maladie Normale",
    "MAN": "Maladie non invalidante",
    "MAI": "Maladie Invalidante",
    "RET": "Retard",
    "IRR": "Absence Irrégulière",
    "CPN": "Congé Payé",
    "CSP": "Congé spécial",
    "CSS": "Congé sans solde",
    "ALL": "Allaitement",
    "MAT": "Maternité",
    "FRM": "Formation",
    "ACT": "Accident de travail",
    "REC": "Récupération",
    "ODM": "Ordre de mission",
    "DEP": "Décès Père",
    "DEM": "Décès Mère",
    "MAR": "Mariage Collaborateur",
    "NAI": "Naissance Enfant",
    "MDP": "Mise en Disponibilité",
    "PEL": "Pelerinage",
}
# motifs "courants" (hors maladie/retard) pour le bruit de fond
MOTIFS_COURANTS = ["CPN", "CSP", "REC", "ODM", "FRM", "ALL", "MAT", "MAR", "NAI", "DEP", "DEM"]

# Motifs de départ (réels)
MOTIFS_DEPART = [
    "Démission",
    "Retraite",
    "Mobilité Groupe",
    "Abandon de poste",
    "Invalidité",
    "Licenciement",
    "Fin de contrat",
]
# motifs plutôt associés à un mal-être (utilisés par le signal, PAS comme label)
MOTIFS_DEPART_MALAISE = ["Démission", "Abandon de poste", "Invalidité"]


def rand_date(an_min, an_max):
    an = rng.integers(an_min, an_max + 1)
    mois = rng.integers(1, 13)
    jour = rng.integers(1, 28)
    return f"{an:04d}-{mois:02d}-{jour:02d}"


# =====================================================================
# 1) EMPLOYÉS
# =====================================================================
def generer_employes(n):
    uo = rng.choice(UO_CODES, n)
    rs = [TYPES_UO[c][1] for c in uo]
    df = pd.DataFrame(
        {
            "Matricule": [f"{rng.integers(10000, 99999)}" for _ in range(n)],
            "Sexe": rng.choice(["M", "F"], n, p=[0.55, 0.45]),
            "DateNaissance": [rand_date(1965, 2000) for _ in range(n)],
            "DateEntree": [rand_date(2000, 2022) for _ in range(n)],
            "Qualification": rng.choice(GRADE_CODES, n, p=GRADE_PROBS),
            "Fonction": rng.choice(FONCTIONS, n),
            "TypeUO": uo,
            "RS": rs,
            "PoleRegion": rng.choice(POLES, n),
            "SalaireBrutMAD": rng.integers(6000, 40000, n),
        }
    )
    return df


# =====================================================================
# 2) SIGNAL psychosocial latent (caché) + statut de départ
# =====================================================================
def assigner_signal(df):
    n = len(df)
    df = df.copy()
    df["_a_quitte"] = rng.binomial(1, 0.12, n)
    df["_malaise"] = 0
    partants = df["_a_quitte"] == 1
    # parmi les partants, ~45 % ont un mal-être latent
    df.loc[partants, "_malaise"] = rng.choice([0, 1], partants.sum(), p=[0.55, 0.45])
    df["_annee_depart"] = np.where(partants, rng.choice([2021, 2022, 2023, 2024], n), 0)
    return df


# =====================================================================
# 3) ABSENCES (au format réel) — avec signal intégré
# =====================================================================
def generer_absences(emp):
    lignes = []
    for _, e in emp.iterrows():
        malaise = e["_malaise"] == 1
        an_dep = e["_annee_depart"]

        # bruit de fond : 0 à 6 absences courantes
        for _ in range(rng.integers(0, 7)):
            code = rng.choice(MOTIFS_COURANTS)
            lignes.append(_ligne_abs(e, code, rng.integers(1, 6), rand_date(2021, 2024)))

        # signal : si mal-être -> absences maladie + retards + certificats psy avant le départ
        if malaise:
            an = an_dep if an_dep else 2024
            for _ in range(rng.integers(3, 9)):  # maladies
                code = rng.choice(["MAL", "MAN", "MAI"], p=[0.4, 0.45, 0.15])
                cert = "Certificat Psychiatrique" if rng.random() < 0.6 else "Certificat Médical"
                lignes.append(
                    _ligne_abs(
                        e,
                        code,
                        rng.integers(1, 8),
                        f"{an}-{rng.integers(1,13):02d}-{rng.integers(1,28):02d}",
                        justif=cert,
                    )
                )
            for _ in range(rng.integers(4, 12)):  # retards
                lignes.append(_ligne_abs(e, "RET", 0, f"{an}-{rng.integers(1,13):02d}-{rng.integers(1,28):02d}"))
        else:
            # employés stables : qq retards/maladies bénins
            for _ in range(rng.integers(0, 3)):
                lignes.append(
                    _ligne_abs(e, rng.choice(["MAL", "MAN", "RET"]), rng.integers(0, 3), rand_date(2021, 2024))
                )
    return pd.DataFrame(lignes)


def _ligne_abs(e, code, jours, date_debut, justif=""):
    return {
        "Matricule": e["Matricule"],
        "Qualification": e["Qualification"],
        "DateDebut": date_debut,
        "NombreJours": int(jours),
        "MotifAbsence": code,
        "LibelleMotif": MOTIFS_ABSENCE.get(code, code),
        "TypeUO": e["TypeUO"],
        "RS": e["RS"],
        "PoleRegion": e["PoleRegion"],
        "Justificatif": justif,
    }


# =====================================================================
# 4) DÉPARTS (au format réel)
# =====================================================================
def generer_departs(emp):
    lignes = []
    for _, e in emp[emp["_a_quitte"] == 1].iterrows():
        an = e["_annee_depart"]
        # motif : si mal-être -> plutôt démission/abandon ; sinon motif neutre
        if e["_malaise"] == 1:
            motif = rng.choice(MOTIFS_DEPART_MALAISE)
        else:
            motif = rng.choice(MOTIFS_DEPART)
        lignes.append(
            {
                "Matricule": e["Matricule"],
                "DateDeSortieAdm": f"{an}-{rng.integers(1,13):02d}-{rng.integers(1,28):02d}",
                "MotSitApresSortie": motif,
                "Qualification": e["Qualification"],
                "RS": e["RS"],
                "PoleRegion": e["PoleRegion"],
                "Fonction": e["Fonction"],
            }
        )
    return pd.DataFrame(lignes)


# =====================================================================
# MAIN
# =====================================================================
def main(n=2000, sortie="HR_DATA_REELLE.xlsx"):
    print(f"[1] Génération de {n} employés (référentiels réels BOA)...")
    emp = generer_employes(n)
    emp = assigner_signal(emp)

    print("[2] Génération des absences (signal psychosocial intégré)...")
    absences = generer_absences(emp)

    print("[3] Génération des départs...")
    departs = generer_departs(emp)

    # On retire les colonnes techniques cachées (_a_quitte, _malaise, _annee_depart)
    emp_public = emp.drop(columns=["_a_quitte", "_malaise", "_annee_depart"])

    print(f"[4] Export vers {sortie}...")
    with pd.ExcelWriter(sortie, engine="openpyxl") as xl:
        emp_public.to_excel(xl, sheet_name="employes", index=False)
        absences.to_excel(xl, sheet_name="absences", index=False)
        departs.to_excel(xl, sheet_name="departs", index=False)

    print("\n" + "=" * 55)
    print("  RÉSUMÉ")
    print("=" * 55)
    print(f"  Employés      : {len(emp)}")
    print(f"  Absences      : {len(absences)}")
    print(f"  Départs       : {len(departs)}")
    print(f"  (dont avec mal-être latent : {int(emp['_malaise'].sum())} " f"-> à retrouver par VOTRE labellisation)")
    print(f"\n  Fichier généré : {sortie}")
    print("  Feuilles : employes | absences | departs")
    print("=" * 55)


if __name__ == "__main__":
    main()
