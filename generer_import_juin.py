# -*- coding: utf-8 -*-
"""
generer_import_juin.py
======================
Génère un fichier Excel IMPORTABLE (page « Import HR ») contenant les données
du cycle 2026-06 pour les EMPLOYÉS DÉJÀ EN BASE (mêmes matricules).

But : tester la MÉTHODE D'IMPORT depuis le dashboard.
Signal intégré : les employés du RÉSEAU portent des marqueurs psychosociaux
plus forts que ceux du SIÈGE (plus d'arrêts maladie + certificats psy + retards
+ heures sup + soldes congés bas + sanctions) → après passage du pipeline, le
réseau ressortira plus à risque que le siège.

Sortie : HR_IMPORT_2026-06_REEL.xlsx   (1 feuille par table, en-têtes ligne 1)
Lancer  : python generer_import_juin.py
"""

import os

import numpy as np
import pandas as pd
from sqlalchemy import create_engine

ANNEE, MOIS = 2026, 6
OUTPUT = f"HR_IMPORT_{ANNEE}-{MOIS:02d}_REEL.xlsx"
SEED = 606
rng = np.random.default_rng(SEED)

MOTIFS_ABS = {
    "MAL": "Maladie Normale",
    "MAN": "Maladie non invalidante",
    "MAI": "Maladie Invalidante",
    "RET": "Retard",
    "CPN": "Congé Payé",
    "REC": "Récupération",
    "ODM": "Ordre de mission",
}
TITRES_FORM = [
    "Conformité LCB-FT",
    "Excel avancé",
    "Risque de crédit",
    "Relation client",
    "Cybersécurité",
    "Management d'équipe",
    "Data & Reporting",
]
TYPES_SANC = ["Avertissement", "Blâme", "Mise à pied", "Rappel à l'ordre"]


def get_engine():
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except Exception:
        pass
    u = os.getenv("POSTGRES_USER", "rps_user")
    p = os.getenv("POSTGRES_PASSWORD", "rps_secure_2024")
    db = os.getenv("POSTGRES_DB", "rps_db")
    h = os.getenv("POSTGRES_HOST_LOCAL") or "localhost"
    port = os.getenv("POSTGRES_PORT", "5432")
    return create_engine(f"postgresql+psycopg2://{u}:{p}@{h}:{port}/{db}", pool_pre_ping=True)


def d(an, mo=None, jo=None):
    mo = mo or int(rng.integers(1, 13))
    jo = jo or int(rng.integers(1, 28))
    return f"{an:04d}-{mo:02d}-{jo:02d}"


# ── Colonnes employes ré-exportées (UPSERT no-op des employés existants) ──────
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
    "ville_residence",
    "type_contrat",
    "qualification",
    "classification",
    "echelon",
    "date_entree",
    "anciennete_ans",
    "salaire_brut_mad",
    "attrition",
    "attrition_psy",
    "hier_pole",
    "hier_direction",
    "hier_departement",
    "hier_division",
    "hier_service",
    "hier_type_uo",
    "hier_reseau_siege",
]


def main():
    eng = get_engine()
    print("[1] Lecture des employés actifs déjà en base…")
    emp = pd.read_sql(f"SELECT {', '.join(EMP_COLS)} FROM employes WHERE attrition = 0", eng)
    n = len(emp)
    print(f"    {n} employés.")

    # Dates → chaînes (round-trip Excel sûr)
    for c in ("date_naissance", "date_entree"):
        emp[c] = emp[c].astype(str).replace({"NaT": "", "None": ""})

    is_res = emp["hier_reseau_siege"].fillna("").str.contains("seau", case=False).values
    mats = emp["matricule"].values
    uos = emp["unite_organisat"].fillna("").values
    ids = emp["identifiant_emploi"].fillna("").values

    absL, cgL, evL, fmL, ptL, scL, hrL = [], [], [], [], [], [], []

    for i in range(n):
        mat, res = mats[i], is_res[i]
        uo, idf = uos[i], ids[i]

        # ── ABSENCES ─────────────────────────────────────────────────────────
        n_bg = int(rng.integers(0, 4))
        for _ in range(n_bg):
            code = rng.choice(["CPN", "REC", "ODM"])
            absL.append(_abs(mat, code, int(rng.integers(1, 5)), d(2025 + int(rng.random() < 0.5)), uo, idf))
        if res:
            for _ in range(int(rng.integers(4, 10))):  # maladies + certificats psy
                code = rng.choice(["MAL", "MAN", "MAI"], p=[0.4, 0.45, 0.15])
                psy = rng.random() < 0.6
                absL.append(
                    _abs(
                        mat,
                        code,
                        int(rng.integers(1, 8)),
                        d(ANNEE),
                        uo,
                        idf,
                        just="Certificat Psychiatrique" if psy else "Certificat Médical",
                        cert=int(psy),
                    )
                )
            for _ in range(int(rng.integers(3, 9))):  # retards
                absL.append(_abs(mat, "RET", 0, d(ANNEE), uo, idf, retard=1, nbret=int(rng.integers(2, 6))))
        else:
            for _ in range(int(rng.integers(0, 3))):
                absL.append(_abs(mat, rng.choice(["MAL", "MAN", "RET"]), int(rng.integers(0, 3)), d(ANNEE), uo, idf))

        # ── CONGÉS (réseau : solde bas = surcharge) ──────────────────────────
        solde = int(rng.integers(0, 6)) if res else int(rng.integers(8, 26))
        cgL.append({"matricule": mat, "annee": ANNEE, "droits_restants_n": solde, "total_solde": solde})

        # ── ÉVALUATIONS ──────────────────────────────────────────────────────
        for an in (ANNEE - 2, ANNEE - 1):
            n1 = round(float(rng.uniform(2.0, 3.0) if res else rng.uniform(3.2, 4.6)), 2)
            auto = round(min(5.0, n1 + (rng.uniform(0.8, 1.8) if res else rng.uniform(-0.3, 0.6))), 2)
            evL.append(
                {
                    "matricule": mat,
                    "annee": an,
                    "auto_evaluation": auto,
                    "note_n1": n1,
                    "note_n2": round(float(min(5, max(1, n1 + rng.uniform(-0.3, 0.3)))), 2),
                    "potentiel": rng.choice(
                        ["Faible", "Moyen", "Fort"], p=[0.5, 0.4, 0.1] if res else [0.15, 0.5, 0.35]
                    ),
                    "souhait_moyen_terme": rng.choice(["Évolution", "Stabilité", "Mobilité"]),
                    "ecart_auto_n1": round(auto - n1, 2),
                }
            )

        # ── FORMATIONS ───────────────────────────────────────────────────────
        for _ in range(int(rng.integers(0, 2)) if res else int(rng.integers(1, 4))):
            st_ = rng.choice(["Réalisée", "Abandonnée", "Planifiée"], p=[0.4, 0.5, 0.1] if res else [0.8, 0.1, 0.1])
            db_ = d(ANNEE, int(rng.integers(1, 7)))
            fmL.append(
                {
                    "matricule": mat,
                    "titre": rng.choice(TITRES_FORM),
                    "categorie": rng.choice(["Métier", "Réglementaire", "Soft skills"]),
                    "date_debut": db_,
                    "date_fin": db_,
                    "statut": st_,
                    "heures": int(rng.choice([7, 14, 21, 35])),
                }
            )

        # ── POINTAGE (heures sup, mois 1..6) ─────────────────────────────────
        for mo in range(1, MOIS + 1):
            hs = round(float(rng.uniform(20, 50) if res else rng.uniform(0, 12)), 1)
            ptL.append(
                {
                    "matricule": mat,
                    "annee": ANNEE,
                    "mois": mo,
                    "nb_heures_sup": hs,
                    "nb_jours_travailles": int(rng.integers(18, 23)),
                }
            )

        # ── SANCTIONS ────────────────────────────────────────────────────────
        if (res and rng.random() < 0.30) or (not res and rng.random() < 0.04):
            scL.append(
                {
                    "matricule": mat,
                    "type_sanction": rng.choice(TYPES_SANC),
                    "date_sanction": d(ANNEE),
                    "motif": "Manquement disciplinaire",
                    "gravite": int(rng.integers(1, 4)),
                    "annee": ANNEE,
                }
            )

        # ── HISTORIQUE RESPONSABLE (instabilité managériale) ─────────────────
        n_chg = int(rng.integers(2, 4)) if res else 1
        for k in range(n_chg):
            an = ANNEE - n_chg + k
            hrL.append(
                {
                    "matricule": mat,
                    "responsable_matricule": str(int(rng.integers(800000, 899999))),
                    "date_debut": d(an, 1, 1),
                    "date_fin": (d(an, 12, 31) if k < n_chg - 1 else None),
                }
            )

    sheets = {
        "employes": emp,
        "absences": pd.DataFrame(absL),
        "conges": pd.DataFrame(cgL),
        "evaluations": pd.DataFrame(evL),
        "formations": pd.DataFrame(fmL),
        "pointage": pd.DataFrame(ptL),
        "sanctions": pd.DataFrame(scL),
        "historique_responsable": pd.DataFrame(hrL),
    }

    print(f"[2] Écriture de {OUTPUT}…")
    with pd.ExcelWriter(OUTPUT, engine="openpyxl") as xl:
        for name, df in sheets.items():
            df.to_excel(xl, sheet_name=name, index=False)

    print("\n" + "=" * 52)
    print(f"  Fichier : {OUTPUT}")
    print(f"  Réseau : {int(is_res.sum())}  |  Siège : {int((~is_res).sum())}")
    for name, df in sheets.items():
        print(f"    - {name:<24}: {len(df):>7} lignes")
    print("=" * 52)
    print("  → Importez-le via le dashboard (page « Import HR »).")


def _abs(mat, code, jours, date_debut, uo, idf, just="", cert=0, retard=0, nbret=0):
    return {
        "matricule": mat,
        "date_debut": date_debut,
        "date_fin": date_debut,
        "motif_absence": MOTIFS_ABS.get(code, code),
        "motif_code": code,
        "nombre_jours": int(jours),
        "type_justificatif": just,
        "retard_matin": int(retard),
        "nb_retards_mois": int(nbret),
        "cert_psy": int(cert),
        "annee": int(date_debut[:4]),
        "unite_organisat": uo,
        "identifiant_emploi": idf,
    }


if __name__ == "__main__":
    main()
