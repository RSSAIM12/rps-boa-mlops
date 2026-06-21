# -*- coding: utf-8 -*-
"""
generer_import_hr.py — Génère un fichier Excel IMPORTABLE par la page « Import HR »
==================================================================================
Produit un .xlsx au FORMAT EXACT attendu par etl_hr :
  - 1 feuille par table DB (employes, absences, conges, evaluations, formations,
    missions, mobilites, diplomes, pointage, historique_responsable, sanctions)
  - en-têtes en LIGNE 1 = noms EXACTS des colonnes PostgreSQL (mode passthrough)
  - matricule cohérent entre toutes les feuilles
Un signal psychosocial latent est injecté dans ~15 % des employés (plus d'absences
maladie + certificats psychiatriques + retards + heures sup + notes basses).
"""

import numpy as np
import pandas as pd

SEED = 2026
rng = np.random.default_rng(SEED)

# ─── Référentiels réels BOA ──────────────────────────────────────────────────
GRADES = ["EMS", "EMP", "CL2", "CL3", "CL4", "CL5", "CL6", "CL7", "SDI", "DIA", "DIR"]
GRADE_PROBS = [0.10, 0.34, 0.14, 0.12, 0.09, 0.07, 0.05, 0.04, 0.02, 0.02, 0.01]

FONCTIONS = [
    "Conseiller de Clientèle Particuliers",
    "Conseiller de Clientèle Professionnelle et TPE",
    "Chargé d'Affaires Entreprises",
    "Directeur d'agence Citadine",
    "Caissier Central",
    "Guichetier / Arrière Guichet",
    "Chargé d'Appui Commercial",
    "Analyste Crédit",
    "Analyste Risques Opérationnels",
    "Gestionnaire Paie",
    "Gestionnaire Assiduité et Congés",
    "Chargé de recrutement",
    "Comptable",
    "Contrôleur Agence",
    "Chargé de Recouvrement",
    "Chef de Projet SI",
    "Conseiller Clientèle à Distance",
    "Agent Back Office",
]

TYPES_UO = {
    "AGS": ("Agence Satellite", "Reseau"),
    "CIT": ("Citadine", "Reseau"),
    "CON": ("Contact", "Reseau"),
    "BRA": ("Branche", "Reseau"),
    "DIR": ("Direction de niveau 1", "Siege"),
    "DPT": ("Département", "Siege"),
    "POL": ("Pôle", "Siege"),
    "SER": ("Service", "Siege"),
}
UO_CODES = list(TYPES_UO.keys())

POLES = [
    "Souss Massa Provinces du Sud",
    "Corporate & Investment Banking",
    "Fonctions Groupe/COO",
    "Grand Casablanca",
    "Régions Maroc",
    "Retail & Réseau",
]
DIRECTIONS = [
    "Direction Réseau Sud",
    "Direction Capital Humain",
    "Direction Financière",
    "Direction des Risques",
    "Direction SI Groupe",
    "Direction Commerciale",
]
VILLES = [
    "Casablanca",
    "Rabat",
    "Marrakech",
    "Agadir",
    "Fès",
    "Tanger",
    "Meknès",
    "Oujda",
    "Kénitra",
    "Tétouan",
    "Safi",
    "El Jadida",
]
NOMS = [
    "El Amrani",
    "Benani",
    "Cherkaoui",
    "Idrissi",
    "Alaoui",
    "Bennani",
    "Fassi",
    "Tazi",
    "Berrada",
    "Sqalli",
    "Lahlou",
    "El Khattabi",
    "Sebti",
    "Chraibi",
    "Naciri",
    "Bennis",
    "Kabbaj",
    "Tahiri",
    "Ouazzani",
    "Hajji",
    "Saadi",
    "Mansouri",
]
PRENOMS_M = [
    "Mohamed",
    "Youssef",
    "Hamza",
    "Omar",
    "Reda",
    "Anas",
    "Khalid",
    "Said",
    "Karim",
    "Mehdi",
    "Yassine",
    "Othmane",
    "Adil",
    "Rachid",
    "Ayoub",
]
PRENOMS_F = [
    "Fatima",
    "Sara",
    "Imane",
    "Salma",
    "Hajar",
    "Nada",
    "Khadija",
    "Meryem",
    "Hanae",
    "Asmae",
    "Ghizlane",
    "Loubna",
    "Siham",
    "Naima",
    "Soukaina",
]
NIVEAUX_ETUDES = ["Bac+2", "Bac+3", "Bac+4", "Bac+5"]
SIT_FAM = ["Célibataire", "Marié(e)", "Divorcé(e)"]

MOTIFS_ABS = {
    "MAL": "Maladie Normale",
    "MAN": "Maladie non invalidante",
    "MAI": "Maladie Invalidante",
    "RET": "Retard",
    "IRR": "Absence Irrégulière",
    "CPN": "Congé Payé",
    "REC": "Récupération",
    "ODM": "Ordre de mission",
    "FRM": "Formation",
}
MOTIFS_COURANTS = ["CPN", "REC", "ODM", "FRM"]


def d(an, mo=None, jo=None):
    mo = mo or int(rng.integers(1, 13))
    jo = jo or int(rng.integers(1, 28))
    return f"{an:04d}-{mo:02d}-{jo:02d}"


def gen_employes(n, annee_ref):
    matricules = [str(m) for m in rng.choice(np.arange(900000, 999999), size=n, replace=False)]
    rows, signal = [], {}
    for mat in matricules:
        malaise = rng.random() < 0.15
        signal[mat] = malaise
        sexe = rng.choice(["M", "F"], p=[0.55, 0.45])
        prenom = rng.choice(PRENOMS_M if sexe == "M" else PRENOMS_F)
        uo = rng.choice(UO_CODES)
        lib_uo, rs = TYPES_UO[uo]
        an_entree = int(rng.integers(2001, 2023))
        rows.append(
            {
                "matricule": mat,
                "nom_naissance": rng.choice(NOMS),
                "prenom": prenom,
                "sexe": sexe,
                "date_naissance": d(int(rng.integers(1968, 2001))),
                "situation_familiale": rng.choice(SIT_FAM, p=[0.35, 0.55, 0.10]),
                "nb_enfants": int(rng.integers(0, 5)),
                "niveau_etudes": rng.choice(NIVEAUX_ETUDES),
                "identifiant_emploi": f"FCT{int(rng.integers(100, 999))}",
                "poste": rng.choice(FONCTIONS),
                "unite_organisat": f"{lib_uo} {rng.choice(VILLES)}",
                "niveau_pole": rng.choice(POLES),
                "niveau_direction": rng.choice(DIRECTIONS),
                "hier_pole": rng.choice(POLES),
                "hier_direction": rng.choice(DIRECTIONS),
                "hier_departement": "Département " + rng.choice(["Exploitation", "Support", "Commercial"]),
                "hier_division": "Division " + rng.choice(["Nord", "Sud", "Centre"]),
                "hier_service": f"{lib_uo} {rng.choice(VILLES)}",
                "hier_type_uo": uo,
                "hier_reseau_siege": rs,
                "ville_residence": rng.choice(VILLES),
                "type_contrat": rng.choice(["CDI", "CDD"], p=[0.9, 0.1]),
                "qualification": rng.choice(GRADES, p=GRADE_PROBS),
                "classification": rng.choice(["Cadre", "Employé", "Maîtrise"]),
                "echelon": int(rng.integers(1, 10)),
                "date_entree": d(an_entree),
                "anciennete_ans": round((annee_ref - an_entree) + float(rng.random()), 2),
                "salaire_brut_mad": int(rng.integers(6000, 40000)),
            }
        )
    return pd.DataFrame(rows), signal


def _abs(e, code, jours, date_debut, just="", cert_psy=0, retard=0, nb_ret=0):
    return {
        "matricule": e["matricule"],
        "date_debut": date_debut,
        "date_fin": date_debut,
        "motif_absence": MOTIFS_ABS.get(code, code),
        "motif_code": code,
        "nombre_jours": int(jours),
        "type_justificatif": just,
        "retard_matin": int(retard),
        "nb_retards_mois": int(nb_ret),
        "cert_psy": int(cert_psy),
        "annee": int(date_debut[:4]),
        "unite_organisat": e["unite_organisat"],
        "identifiant_emploi": e["identifiant_emploi"],
    }


def gen_absences(emp, signal, annee_ref):
    L = []
    for _, e in emp.iterrows():
        mal = signal[e["matricule"]]
        for _ in range(int(rng.integers(0, 6))):
            code = rng.choice(MOTIFS_COURANTS)
            L.append(_abs(e, code, int(rng.integers(1, 5)), d(int(rng.integers(annee_ref - 1, annee_ref + 1)))))
        if mal:
            for _ in range(int(rng.integers(3, 9))):
                code = rng.choice(["MAL", "MAN", "MAI"], p=[0.4, 0.45, 0.15])
                psy = rng.random() < 0.6
                L.append(
                    _abs(
                        e,
                        code,
                        int(rng.integers(1, 8)),
                        d(annee_ref),
                        just="Certificat Psychiatrique" if psy else "Certificat Médical",
                        cert_psy=1 if psy else 0,
                    )
                )
            for _ in range(int(rng.integers(4, 11))):
                L.append(_abs(e, "RET", 0, d(annee_ref), retard=1, nb_ret=int(rng.integers(2, 6))))
        else:
            for _ in range(int(rng.integers(0, 3))):
                L.append(
                    _abs(
                        e,
                        rng.choice(["MAL", "MAN", "RET"]),
                        int(rng.integers(0, 3)),
                        d(int(rng.integers(annee_ref - 1, annee_ref + 1))),
                    )
                )
    return pd.DataFrame(L)


def gen_evaluations(emp, signal, annee_ref):
    L = []
    for _, e in emp.iterrows():
        mal = signal[e["matricule"]]
        for an in (annee_ref - 2, annee_ref - 1):
            note_n1 = round(float(rng.uniform(2.0, 3.0) if mal else rng.uniform(3.0, 4.7)), 2)
            auto = round(min(5.0, note_n1 + (rng.uniform(0.8, 1.8) if mal else rng.uniform(-0.3, 0.6))), 2)
            L.append(
                {
                    "matricule": e["matricule"],
                    "annee": an,
                    "auto_evaluation": auto,
                    "note_n1": note_n1,
                    "note_n2": round(float(min(5.0, max(1.0, note_n1 + rng.uniform(-0.3, 0.3)))), 2),
                    "potentiel": rng.choice(
                        ["Faible", "Moyen", "Fort"], p=([0.5, 0.4, 0.1] if mal else [0.15, 0.5, 0.35])
                    ),
                    "souhait_moyen_terme": rng.choice(["Évolution", "Stabilité", "Mobilité"]),
                    "ecart_auto_n1": round(auto - note_n1, 2),
                }
            )
    return pd.DataFrame(L)


def gen_conges(emp, signal, annee_ref):
    L = []
    for _, e in emp.iterrows():
        mal = signal[e["matricule"]]
        solde = int(rng.integers(0, 4)) if mal else int(rng.integers(5, 26))
        L.append({"matricule": e["matricule"], "annee": annee_ref, "droits_restants_n": solde, "total_solde": solde})
    return pd.DataFrame(L)


def gen_pointage(emp, signal, annee_ref, mois_ref):
    L = []
    for _, e in emp.iterrows():
        mal = signal[e["matricule"]]
        for mo in range(1, mois_ref + 1):
            hs = round(float(rng.uniform(20, 50) if mal else rng.uniform(0, 12)), 1)
            L.append(
                {
                    "matricule": e["matricule"],
                    "annee": annee_ref,
                    "mois": mo,
                    "nb_heures_sup": hs,
                    "nb_jours_travailles": int(rng.integers(18, 23)),
                }
            )
    return pd.DataFrame(L)


def gen_formations(emp, signal, annee_ref):
    titres = [
        "Conformité LCB-FT",
        "Excel avancé",
        "Risque de crédit",
        "Relation client",
        "Cybersécurité",
        "Management d'équipe",
        "Finance islamique",
        "Data & Reporting",
    ]
    L = []
    for _, e in emp.iterrows():
        mal = signal[e["matricule"]]
        for _ in range(int(rng.integers(0, 2)) if mal else int(rng.integers(1, 4))):
            statut = rng.choice(
                ["Réalisée", "Abandonnée", "Planifiée"], p=([0.4, 0.5, 0.1] if mal else [0.8, 0.1, 0.1])
            )
            db_ = d(annee_ref, int(rng.integers(1, 12)))
            L.append(
                {
                    "matricule": e["matricule"],
                    "titre": rng.choice(titres),
                    "categorie": rng.choice(["Métier", "Réglementaire", "Soft skills"]),
                    "date_debut": db_,
                    "date_fin": db_,
                    "statut": statut,
                    "heures": int(rng.choice([7, 14, 21, 35])),
                }
            )
    return pd.DataFrame(L)


def gen_missions(emp, annee_ref):
    L = []
    for _, e in emp.iterrows():
        for _ in range(int(rng.integers(0, 3))):
            db_ = d(annee_ref, int(rng.integers(1, 12)))
            L.append(
                {
                    "matricule": e["matricule"],
                    "date_debut": db_,
                    "date_fin": db_,
                    "lieu_mission": rng.choice(VILLES),
                    "nature_mission": rng.choice(["Audit", "Formation", "Appui agence", "Réunion"]),
                    "montant_total": int(rng.integers(500, 5000)),
                }
            )
    return pd.DataFrame(L)


def gen_mobilites(emp, annee_ref):
    L = []
    for _, e in emp.iterrows():
        if rng.random() < 0.3:
            L.append(
                {
                    "matricule": e["matricule"],
                    "date_debut": d(int(rng.integers(annee_ref - 3, annee_ref))),
                    "poste_dest": rng.choice(FONCTIONS),
                    "unite_dest": e["unite_organisat"],
                }
            )
    return pd.DataFrame(L)


def gen_diplomes(emp):
    dips = ["Licence", "Master", "DUT", "Ingénieur", "BTS"]
    spes = ["Finance", "Gestion", "Informatique", "Économie", "Marketing", "Comptabilité"]
    L = []
    for _, e in emp.iterrows():
        L.append(
            {
                "matricule": e["matricule"],
                "niveau": e["niveau_etudes"],
                "diplome": rng.choice(dips),
                "specialite": rng.choice(spes),
                "etablissement": rng.choice(["ENCG", "FSJES", "ENSA", "ISCAE", "EMI"]),
                "date_obtention": d(int(rng.integers(1995, 2020))),
            }
        )
    return pd.DataFrame(L)


def gen_hist_resp(emp, signal, annee_ref):
    L = []
    for _, e in emp.iterrows():
        mal = signal[e["matricule"]]
        n_chg = int(rng.integers(2, 4)) if mal else int(rng.integers(1, 2))
        for k in range(n_chg):
            an = annee_ref - n_chg + k
            L.append(
                {
                    "matricule": e["matricule"],
                    "responsable_matricule": str(int(rng.integers(800000, 899999))),
                    "date_debut": d(an, 1, 1),
                    "date_fin": (d(an, 12, 31) if k < n_chg - 1 else None),
                }
            )
    return pd.DataFrame(L)


def gen_sanctions(emp, signal, annee_ref):
    types = ["Avertissement", "Blâme", "Mise à pied", "Rappel à l'ordre"]
    L = []
    for _, e in emp.iterrows():
        mal = signal[e["matricule"]]
        if (mal and rng.random() < 0.35) or (not mal and rng.random() < 0.05):
            L.append(
                {
                    "matricule": e["matricule"],
                    "type_sanction": rng.choice(types),
                    "date_sanction": d(annee_ref),
                    "motif": "Manquement disciplinaire",
                    "gravite": int(rng.integers(1, 4)),
                    "annee": annee_ref,
                }
            )
    return pd.DataFrame(L)


def main(n_employes, annee, mois, output):
    print(f"[1] {n_employes} employes (ref. BOA) - periode {annee}-{mois:02d}...")
    emp, signal = gen_employes(n_employes, annee)
    sheets = {
        "employes": emp,
        "absences": gen_absences(emp, signal, annee),
        "conges": gen_conges(emp, signal, annee),
        "evaluations": gen_evaluations(emp, signal, annee),
        "formations": gen_formations(emp, signal, annee),
        "missions": gen_missions(emp, annee),
        "mobilites": gen_mobilites(emp, annee),
        "diplomes": gen_diplomes(emp),
        "pointage": gen_pointage(emp, signal, annee, mois),
        "historique_responsable": gen_hist_resp(emp, signal, annee),
        "sanctions": gen_sanctions(emp, signal, annee),
    }

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for name, df in sheets.items():
            df.to_excel(writer, sheet_name=name, index=False)  # en-tetes en ligne 1

    n_mal = sum(1 for v in signal.values() if v)
    print("\n" + "=" * 56)
    print(f"  Fichier genere : {output}")
    print(f"  Employes       : {len(emp)}  (dont ~{n_mal} avec signal psychosocial)")
    for name, df in sheets.items():
        print(f"    - {name:<24}: {len(df):>5} lignes")
    print("=" * 56)
    print("  Importez-le via le dashboard -> page Import HR.")


if __name__ == "__main__":
    # ─── CONFIG (modifiez si besoin) ─────────────────────────────────────────
    N_EMPLOYES = 50  # nombre d'employes (mettez 6 si vous voulez 6)
    ANNEE = 2026
    MOIS = 6  # mois 6 = juin
    OUTPUT = f"HR_IMPORT_{ANNEE}-{MOIS:02d}_DEMO.xlsx"
    main(N_EMPLOYES, ANNEE, MOIS, OUTPUT)
