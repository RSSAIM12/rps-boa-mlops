"""
Génération de 6000 employés synthétiques BOA + insertion PostgreSQL
"""

import os
import random
import sys
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()
SEED = 42
np.random.seed(SEED)
random.seed(SEED)
N = 6000
TODAY = datetime(2025, 1, 1)

# ── Référentiels BOA ────────────────────────────────────
FONCTIONS = {
    "GUPAI": "Chargé d'Appui Commercial",
    "CCPIGP": "Conseiller Clientèle Part.",
    "CCPRO": "Conseiller Clientèle Pro.",
    "CCETS": "Chargé Affaires Entreprises",
    "CCCORP": "Chargé Clientèle Corporate",
    "CCPHDG": "Conseiller Clientèle Privée",
    "CACCUEIL": "Conseiller d'Accueil",
    "DIRAGA": "Directeur Agence Etendard",
    "DIRAGB": "Directeur Agence Citadine",
    "ANACREDIT": "Analyste Crédit",
    "ANARISKCRD": "Analyste Risques Crédit",
    "ANARISKOPE": "Analyste Risques Opé.",
    "ANADTARISK": "Analyste Data & Risques",
    "RSPDATASCI": "Resp. Data Science",
    "RSPCTRLGES": "Resp. Contrôle Gestion",
    "RSPCOMPTA": "Resp. Comptabilité",
    "RSPPILOTRH": "Resp. Pilotage RH",
    "RSPCHG": "Resp. Capital Humain",
    "RSPGADMRH": "Resp. Gestion Admin RH",
    "RSPREM": "Resp. Rémunération",
    "GESTADM": "Gestionnaire Admin RH",
    "GESTASS": "Gestionnaire Assiduité",
    "GESPAIE": "Gestionnaire Paie",
    "COMPTABLE": "Comptable",
    "COMPSE": "Comptable Sr",
    "GUICHAGUIC": "Guichetier",
    "CHMIS": "Chargé de mission",
    "CHRECR": "Chargé recrutement",
    "INFIRM": "Infirmière",
    "CHAUF": "Chauffeur",
    "AGENTSRVCE": "Agent de service",
    "BPRHREG": "HR Business Partner Région",
    "ANIMCOREG": "Animateur Commercial",
    "PRIVBANKER": "Private Banker",
    "CAICEN": "Caissier Central",
    "ASSDIR": "Assistante Direction",
    "ASSDG": "Assistante DG",
}
QUALIFICATIONS = ["DIA", "EMS", "CL2", "CL3", "CL4", "CL5", "CL6", "CL7", "SDI", "TS1", "TS2", "CAD", "DGA"]
CLASSIFICATIONS = {
    "DIA": "HORS CL.",
    "EMS": "EMPLOYES",
    "CL2": "GRADES",
    "CL3": "GRADES",
    "CL4": "CADRES",
    "CL5": "CADRES",
    "CL6": "CADRES",
    "CL7": "CADRES",
    "SDI": "HORS CL.",
    "TS1": "TECHNICIENS",
    "TS2": "TECHNICIENS",
    "CAD": "CADRES",
    "DGA": "HORS CL.",
}
MOTIFS_ABS = {
    "MAN": "Maladies",
    "MAI": "Maladies",
    "MDP": "Autres",
    "IRR": "Autres",
    "CSS": "Autres",
    "ACT": "Autres",
    "CSP": "Congés Spéciaux",
    "MAT": "Maternité",
    "ALL": "Maternité",
}
JUSTIFICATIFS = {
    "MAN": ["Certificat Médical", "Ordonnance"],
    "MAI": ["Certificat Médical", "Hospitalisation"],
    "MDP": ["Certificat Psychiatrique", "Arrêt Travail PSY", "Ordonnance PSY"],
    "IRR": ["Aucun Justificatif", "Déclaration Honneur"],
    "CSS": ["Convocation Officielle", "Attestation"],
    "ACT": ["Attestation", "Convocation"],
    "CSP": ["Acte Mariage", "Acte Naissance", "Acte Décès"],
    "MAT": ["Certificat Grossesse"],
    "ALL": ["Certificat Allaitement"],
}
MOTIFS_DEPART = [
    "Démission",
    "Retraite Anticipée",
    "Retraite",
    "Révocation",
    "Décès",
    "Invalidité",
    "Abandon de poste",
    "Mobilité Groupe",
    "Fin de contrat",
]
MOTIFS_DEPART_PSY = ["Démission", "Abandon de poste", "Invalidité"]
DEPTS = {
    "DEPT001": ("Réseau Commercial", "Pôle Commercial", "Direction Réseau"),
    "DEPT002": ("Direction Financière", "Pôle Finance", "Direction Finance"),
    "DEPT003": ("Ressources Humaines", "Pôle Support", "DRH Groupe"),
    "DEPT004": ("Systèmes d'Information", "Pôle Technologie", "DSI"),
    "DEPT005": ("Conformité & Contrôle", "Pôle Conformité", "Direction Conformité"),
    "DEPT006": ("Crédit & Risques", "Pôle Risques", "Direction Risques"),
    "DEPT007": ("Marketing", "Pôle Commercial", "Direction Marketing"),
    "DEPT008": ("Opérations & Back-Office", "Pôle Opérations", "Direction Opérations"),
    "DEPT009": ("Direction Générale", "DGE", "Présidence"),
    "DEPT010": ("Audit Interne", "Pôle Contrôle", "Contrôle Général"),
}

POLES_BOA = [
    "DGE Pole",
    "Pôle Particuliers",
    "Pôle Corporate",
    "Région Casablanca",
    "Région Rabat",
    "Région Nord",
    "Région Sud",
]
DIRECTIONS_BOA = [
    "Direction Réseau",
    "Direction Finance",
    "Direction Risques",
    "Direction Capital Humain",
    "Direction IT",
    "Direction Opérations",
]
DIVISIONS_BOA = [
    "Division Retail",
    "CAF Entreprises",
    "Division Trésorerie",
    "Service Recrutement",
    "Agence Digitale",
    "Agence Flagship",
]
TYPES_UO = ["Siège", "Réseau", "Centre d'Affaires", "Agence"]
VILLES = ["Casablanca", "Rabat", "Marrakech", "Fès", "Tanger", "Agadir", "Meknès", "Oujda", "Kenitra", "Tétouan"]
PRENOMS_H = [
    "Mohammed",
    "Ahmed",
    "Youssef",
    "Omar",
    "Khalid",
    "Hamza",
    "Amine",
    "Rachid",
    "Samir",
    "Karim",
    "Mehdi",
    "Hassan",
]
PRENOMS_F = [
    "Fatima",
    "Aicha",
    "Khadija",
    "Zineb",
    "Hafsa",
    "Imane",
    "Sara",
    "Nadia",
    "Loubna",
    "Hasnaa",
    "Meryem",
    "Samira",
]
NOMS = [
    "El Amrani",
    "Benali",
    "Tazi",
    "Hajji",
    "Berrada",
    "Cherkaoui",
    "Idrissi",
    "Moussaoui",
    "Alaoui",
    "Fassi",
    "Ziani",
    "Filali",
]
NIVEAUX = ["Bac", "Bac+2", "Bac+3", "Bac+5"]
DIPLOMES = {
    "Bac": ["Baccalauréat Sciences Éco", "Baccalauréat Maths"],
    "Bac+2": ["BTS Banque", "DUT Gestion", "DEUG Économie"],
    "Bac+3": ["Licence Gestion", "Licence Finance", "Bachelor Commerce"],
    "Bac+5": ["Master Finance", "MBA Banking", "Ingénieur d'État", "Master Audit"],
}
SPECIALITES = [
    "Finance",
    "Informatique",
    "Gestion",
    "Commerce",
    "Économie",
    "Marketing",
    "Droit",
    "Mathématiques",
    "RH",
]
FORMATIONS_NOM = [
    "Nouvelles Pratiques Commerciales",
    "Conformité & LCB-FT",
    "Gestion du Risque Crédit",
    "Leadership & Management",
    "Excel Avancé",
    "Python pour la Finance",
    "Communication Pro",
    "Gestion de Projet",
    "Cybersécurité",
    "Prise en charge du stress",
    "Santé mentale au travail",
]
FORMATIONS_CAT = ["Montée en compétences", "Réglementaire", "Management", "Digital", "Bien-être"]

PSY_RATE = {2021: 0.022, 2022: 0.031, 2023: 0.045, 2024: 0.058}
DEPARTS_AN = {2021: 108, 2022: 132, 2023: 168, 2024: 210}  # total 618 départs sur 6000


def rand_date(sy, ey, sm=1, em=12):
    s = datetime(sy, sm, 1)
    e = datetime(ey, em, 28)
    return s + timedelta(days=random.randint(0, (e - s).days))


def fmt(d):
    return d.strftime("%Y-%m-%d") if d else None


def rand_mat(existing):
    while True:
        m = f"M{random.randint(10000,99999)}"
        if m not in existing:
            return m


# ── Génération employés ─────────────────────────────────
def gen_employes():
    print("[1/8] Génération des employés (6000)...")
    rows, mats = [], set()
    all_fnc = list(FONCTIONS.keys())
    all_dep = list(DEPTS.keys())

    # Calculer départs
    labels = [0] * N
    dep_annees = {}
    dep_idx = list(range(N - sum(DEPARTS_AN.values()), N))
    random.shuffle(dep_idx)
    ptr = 0
    for an, total in sorted(DEPARTS_AN.items()):
        n_psy = int(total * PSY_RATE[an])
        for k in range(total):
            idx = dep_idx[ptr]
            ptr += 1
            labels[idx] = 2 if k < n_psy else 1
            dep_annees[idx] = an

    for i in range(N):
        mat = rand_mat(mats)
        mats.add(mat)
        sexe = random.choice(["H", "H", "H", "F", "F"])
        prenom = random.choice(PRENOMS_H if sexe == "H" else PRENOMS_F)
        nom = random.choice(NOMS)
        niv = random.choices(NIVEAUX, weights=[10, 20, 30, 40])[0]
        label = labels[i]
        an_dep = dep_annees.get(i)

        emb = rand_date(2016, 2023) if label == 2 else (rand_date(2000, 2022) if label == 1 else rand_date(1990, 2022))
        anc = round((TODAY - emb).days / 365.25, 2)
        base = {"Bac": 7500, "Bac+2": 9500, "Bac+3": 13000, "Bac+5": 19000}[niv]
        if label == 2:
            sal = int(base * (1 + 0.02 * anc) * random.uniform(0.78, 1.00))
        elif label == 1:
            sal = int(base * (1 + 0.03 * anc) * random.uniform(0.85, 1.10))
        else:
            sal = int(base * (1 + 0.045 * anc) * random.uniform(0.90, 1.30))

        dep_id = random.choice(all_dep)
        uo = DEPTS[dep_id]

        hier_pole = random.choice(POLES_BOA)
        hier_direction = uo[2]
        hier_departement = uo[0]
        hier_division = random.choice(DIVISIONS_BOA)
        hier_service = (
            f"Service {random.randint(1,5)}" if hier_division != "Agence" else f"Agence {random.randint(100,999)}"
        )
        hier_type_uo = random.choice(TYPES_UO)
        hier_reseau_siege = "Siège" if hier_type_uo == "Siège" else "Réseau"

        code_fnc = random.choice(all_fnc)
        qual = random.choice(QUALIFICATIONS)
        contrat = random.choices(["CDI", "CDD", "Stage", "ANAPEC"], weights=[70, 15, 10, 5])[0]
        date_sortie = rand_date(an_dep, an_dep) if an_dep else None
        mot_sort = (
            (random.choice(MOTIFS_DEPART_PSY) if label == 2 else random.choice(MOTIFS_DEPART)) if an_dep else None
        )
        sit_fam = random.choices(["Célibataire", "Marié", "Divorcé", "Veuf"], weights=[35, 55, 8, 2])[0]
        nb_enf = random.randint(0, 4) if sit_fam == "Marié" else random.randint(0, 1)

        rows.append(
            (
                mat,
                nom,
                prenom,
                sexe,
                fmt(rand_date(1968, 2000)),
                sit_fam,
                nb_enf,
                niv,
                code_fnc,
                FONCTIONS[code_fnc],
                uo[0],
                uo[1],
                uo[2],
                dep_id,
                hier_pole,
                hier_direction,
                hier_departement,
                hier_division,
                hier_service,
                hier_type_uo,
                hier_reseau_siege,
                random.choice(VILLES),
                contrat,
                qual,
                CLASSIFICATIONS[qual],
                random.randint(0, 8),
                fmt(emb),
                anc,
                sal,
                fmt(date_sortie),
                mot_sort,
                1 if label in [1, 2] else 0,
                1 if label == 2 else 0,
                an_dep,
            )
        )
    return rows, mats


# ── Génération absences ─────────────────────────────────
def gen_absences(emp_rows):
    print("[2/8] Génération des absences...")
    rows = []
    motif_keys = list(MOTIFS_ABS.keys())
    for emp in emp_rows:
        mat = emp[0]
        label = 2 if emp[32] == 1 else (1 if emp[31] == 1 else 0)
        an_dep = emp[33]
        nb_base = {0: random.randint(0, 5), 1: random.randint(2, 8), 2: random.randint(5, 14)}[label]
        for annee in [2021, 2022, 2023, 2024]:
            forced = label == 2 and an_dep and annee >= an_dep - 1
            nb_an = nb_base + random.randint(3, 8) if forced else max(0, int(nb_base * random.uniform(0.5, 1.5)))
            for _ in range(nb_an):
                debut = rand_date(annee, annee)
                if forced:
                    motif = random.choices(motif_keys, weights=[8, 8, 35, 20, 5, 5, 5, 5, 5])[0]
                    jours = random.randint(3, 30)
                else:
                    motif = random.choices(motif_keys, weights=[25, 20, 5, 5, 8, 8, 15, 7, 7])[0]
                    jours = random.randint(1, 15)
                justif = random.choice(JUSTIFICATIFS[motif])
                retard = 1 if (forced and random.random() < 0.6) else 0
                nb_ret = random.randint(3, 12) if (forced and retard) else random.randint(0, 2)
                cert = 1 if motif == "MDP" else 0
                rows.append(
                    (
                        mat,
                        fmt(debut),
                        fmt(debut + timedelta(days=jours)),
                        MOTIFS_ABS[motif],
                        motif,
                        jours,
                        justif,
                        retard,
                        nb_ret,
                        cert,
                        annee,
                        emp[10],
                        emp[8],
                    )
                )
    return rows


# ── Génération évaluations ──────────────────────────────
def gen_evaluations(emp_rows):
    print("[3/8] Génération des évaluations...")
    rows = []
    for emp in emp_rows:
        mat = emp[0]
        label = 2 if emp[32] == 1 else (1 if emp[31] == 1 else 0)
        an_dep = emp[33]
        for annee in [2021, 2022, 2023, 2024]:
            if an_dep and annee > an_dep:
                continue
            if label == 2:
                auto = round(random.uniform(3.0, 5.0), 1)
                n1 = round(auto - random.uniform(0.8, 2.0), 1)
                pot = random.choices(["Elevé", "Moyen", "Faible"], weights=[10, 40, 50])[0]
            elif label == 1:
                auto = round(random.uniform(2.5, 4.5), 1)
                n1 = round(auto + random.uniform(-0.5, 0.3), 1)
                pot = random.choices(["Elevé", "Moyen", "Faible"], weights=[20, 50, 30])[0]
            else:
                auto = round(random.uniform(3.0, 5.0), 1)
                n1 = round(auto + random.uniform(-0.3, 0.5), 1)
                pot = random.choices(["Elevé", "Moyen", "Faible"], weights=[40, 45, 15])[0]
            n2 = round(max(1.0, min(5.0, n1 + random.uniform(-0.2, 0.2))), 1)
            n1 = round(max(1.0, min(5.0, n1)), 1)
            ecart = round(auto - n1, 2)
            souhait = random.choice(["Evolution carrière", "Mobilité", "RAS", "Stabilité"])
            rows.append((mat, annee, auto, n1, n2, pot, souhait, ecart))
    return rows


# ── Génération congés ───────────────────────────────────
def gen_conges(emp_rows):
    print("[4/8] Génération des congés...")
    rows = []
    for emp in emp_rows:
        mat = emp[0]
        label = 2 if emp[32] == 1 else (1 if emp[31] == 1 else 0)
        an_dep = emp[33]
        for annee in [2021, 2022, 2023, 2024]:
            if an_dep and annee > an_dep:
                continue
            if label == 2 and an_dep and annee >= an_dep - 1:
                solde = random.randint(0, 8)
            elif label == 0:
                solde = random.randint(10, 80)
            else:
                solde = random.randint(5, 30)
            rows.append((mat, annee, random.randint(18, 31), solde))
    return rows


# ── Génération formations ────────────────────────────────
def gen_formations(emp_rows):
    print("[5/8] Génération des formations...")
    rows = []
    for emp in emp_rows:
        mat = emp[0]
        label = 2 if emp[32] == 1 else (1 if emp[31] == 1 else 0)
        nb = random.randint(0, 2) if label == 2 else random.randint(1, 7)
        for _ in range(nb):
            debut = rand_date(2021, 2024)
            duree = random.choice([1, 2, 3, 5, 8])
            rows.append(
                (
                    mat,
                    random.choice(FORMATIONS_NOM),
                    random.choice(FORMATIONS_CAT),
                    fmt(debut),
                    fmt(debut + timedelta(days=duree)),
                    random.choice(["Terminé", "En cours", "Absent"]),
                    duree * 7,
                )
            )
    return rows


# ── Génération missions ──────────────────────────────────
def gen_missions(emp_rows):
    print("[6/8] Génération des missions...")
    rows = []
    for emp in emp_rows:
        label = 2 if emp[32] == 1 else (1 if emp[31] == 1 else 0)
        nb = random.randint(0, 2) if label == 2 else random.randint(0, 6)
        for _ in range(nb):
            debut = rand_date(2021, 2024)
            rows.append(
                (
                    emp[0],
                    fmt(debut),
                    fmt(debut + timedelta(days=random.randint(1, 7))),
                    random.choice(VILLES + ["Paris", "Dakar", "Abidjan"]),
                    random.choice(["Déplacement Commercial", "Audit", "Formation"]),
                    random.randint(500, 18000),
                )
            )
    return rows


# ── Génération pointage (heures supplémentaires) ────────
def gen_pointage(emp_rows):
    """Heures sup corrélées au risque PSY (label=2 = forte surcharge)."""
    print("[New] Génération du pointage (heures supplémentaires)...")
    rows = []
    for emp in emp_rows:
        mat = emp[0]
        label = 2 if emp[32] == 1 else (1 if emp[31] == 1 else 0)
        for annee in [2022, 2023, 2024]:
            for mois in range(1, 13):
                if label == 2:
                    hsup = round(random.uniform(18, 50), 1)
                elif label == 1:
                    hsup = round(random.uniform(6, 28), 1)
                else:
                    hsup = round(random.uniform(0, 12), 1)
                rows.append((mat, annee, mois, hsup, random.randint(20, 23)))
    return rows


# ── Génération historique responsable (turnover manager) ──
def gen_historique_responsable(emp_rows, all_mats):
    """Changements de manager. Label=2 : 2-4 changements en 3 ans."""
    print("[New] Génération historique responsable (turnover manager)...")
    rows = []
    mat_list = list(all_mats)
    for emp in emp_rows:
        mat = emp[0]
        label = 2 if emp[32] == 1 else (1 if emp[31] == 1 else 0)
        nb_chgt = random.randint(2, 4) if label == 2 else random.randint(1, 2) if label == 1 else random.randint(0, 1)
        if nb_chgt == 0:
            continue
        start = datetime(2021, 1, 1)
        span = (datetime(2024, 12, 31) - start).days
        for k in range(nb_chgt):
            date_debut = start + timedelta(days=random.randint(0, span // max(nb_chgt, 1)))
            date_fin = date_debut + timedelta(days=random.randint(180, 540)) if k < nb_chgt - 1 else None
            rows.append((mat, random.choice(mat_list), fmt(date_debut), fmt(date_fin)))
            if date_fin:
                start = datetime.strptime(date_fin, "%Y-%m-%d")
    return rows


# ── Génération sanctions disciplinaires ─────────────────
def gen_sanctions(emp_rows):
    """Sanctions corrélées au risque PSY. Label=2 : 1-3 sanctions."""
    print("[New] Génération des sanctions disciplinaires...")
    rows = []
    TYPES = ["Avertissement", "Blâme", "Mise à pied", "Rappel à l'ordre"]
    MOTIFS = [
        "Absences répétées non justifiées",
        "Retards récurrents",
        "Comportement inapproprié en réunion",
        "Non-respect des procédures internes",
        "Conflit avec un collègue ou manager",
        "Manquement aux obligations professionnelles",
    ]
    for emp in emp_rows:
        mat = emp[0]
        label = 2 if emp[32] == 1 else (1 if emp[31] == 1 else 0)
        nb_sanc = (
            random.choices([1, 2, 3], weights=[50, 35, 15])[0]
            if label == 2
            else (
                random.choices([0, 1], weights=[70, 30])[0]
                if label == 1
                else random.choices([0, 1], weights=[96, 4])[0]
            )
        )
        for _ in range(nb_sanc):
            annee = random.randint(2021, 2024)
            type_s = random.choices(TYPES, weights=[50, 25, 10, 15])[0]
            gravite = {"Avertissement": 1, "Rappel à l'ordre": 1, "Blâme": 2, "Mise à pied": 3}[type_s]
            rows.append((mat, type_s, fmt(rand_date(annee, annee)), random.choice(MOTIFS), gravite, annee))
    return rows


# ── Génération mobilités ────────────────────────────────
def gen_mobilites(emp_rows):
    print("[7/8] Génération des mobilités...")
    rows = []
    all_fnc = list(FONCTIONS.keys())
    all_dep = list(DEPTS.keys())
    for emp in emp_rows:
        for _ in range(random.randint(0, 3)):
            dep_dest = random.choice(all_dep)
            fnc_dest = random.choice(all_fnc)
            rows.append((emp[0], fmt(rand_date(2010, 2024)), FONCTIONS[fnc_dest], DEPTS[dep_dest][0]))
    return rows


# ── Génération diplômes ─────────────────────────────────
def gen_diplomes(emp_rows):
    print("[8/8] Génération des diplômes...")
    rows = []
    for emp in emp_rows:
        niv = emp[7]
        rows.append(
            (
                emp[0],
                niv,
                random.choice(DIPLOMES[niv]),
                random.choice(SPECIALITES),
                f"Université {random.choice(VILLES)}",
                fmt(rand_date(1988, 2022)),
            )
        )
    return rows


# ── Insertion PostgreSQL ────────────────────────────────
def get_conn():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "postgres"),
        port=int(os.getenv("POSTGRES_PORT", 5432)),
        user=os.getenv("POSTGRES_USER", "rps_user"),
        password=os.getenv("POSTGRES_PASSWORD", "rps_secure_2024"),
        dbname=os.getenv("POSTGRES_DB", "rps_db"),
    )


def bulk_insert(conn, table, cols, rows, batch=500):
    if not rows:
        return
    cur = conn.cursor()
    ph = ",".join(["%s"] * len(cols))
    sql = f"INSERT INTO {table} ({','.join(cols)}) VALUES ({ph}) ON CONFLICT DO NOTHING"
    for i in range(0, len(rows), batch):
        cur.executemany(sql, rows[i : i + batch])
        conn.commit()
    cur.close()


def main():
    print("=" * 60)
    print(" SEED DATA — 6000 EMPLOYÉS BOA")
    print("=" * 60)
    emp_rows, all_mats = gen_employes()
    abs_rows = gen_absences(emp_rows)
    eval_rows = gen_evaluations(emp_rows)
    cng_rows = gen_conges(emp_rows)
    form_rows = gen_formations(emp_rows)
    mis_rows = gen_missions(emp_rows)
    mob_rows = gen_mobilites(emp_rows)
    dip_rows = gen_diplomes(emp_rows)
    pt_rows = gen_pointage(emp_rows)
    hr_rows = gen_historique_responsable(emp_rows, all_mats)
    sanc_rows = gen_sanctions(emp_rows)

    print("\nConnexion PostgreSQL...")
    conn = get_conn()

    print("Insertion employes...")
    bulk_insert(
        conn,
        "employes",
        [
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
            "date_sortie_adm",
            "mot_situation_sortie",
            "attrition",
            "attrition_psy",
            "annee_depart",
        ],
        emp_rows,
    )

    print("Insertion absences...")
    bulk_insert(
        conn,
        "absences",
        [
            "matricule",
            "date_debut",
            "date_fin",
            "motif_absence",
            "motif_code",
            "nombre_jours",
            "type_justificatif",
            "retard_matin",
            "nb_retards_mois",
            "cert_psy",
            "annee",
            "unite_organisat",
            "identifiant_emploi",
        ],
        abs_rows,
    )

    print("Insertion evaluations...")
    bulk_insert(
        conn,
        "evaluations",
        [
            "matricule",
            "annee",
            "auto_evaluation",
            "note_n1",
            "note_n2",
            "potentiel",
            "souhait_moyen_terme",
            "ecart_auto_n1",
        ],
        eval_rows,
    )

    print("Insertion conges...")
    bulk_insert(conn, "conges", ["matricule", "annee", "droits_restants_n", "total_solde"], cng_rows)

    print("Insertion formations...")
    bulk_insert(
        conn, "formations", ["matricule", "titre", "categorie", "date_debut", "date_fin", "statut", "heures"], form_rows
    )

    print("Insertion missions...")
    bulk_insert(
        conn,
        "missions",
        ["matricule", "date_debut", "date_fin", "lieu_mission", "nature_mission", "montant_total"],
        mis_rows,
    )

    print("Insertion mobilites...")
    bulk_insert(conn, "mobilites", ["matricule", "date_debut", "poste_dest", "unite_dest"], mob_rows)

    print("Insertion diplomes...")
    bulk_insert(
        conn, "diplomes", ["matricule", "niveau", "diplome", "specialite", "etablissement", "date_obtention"], dip_rows
    )

    print("Insertion pointage (heures sup)...")
    bulk_insert(conn, "pointage", ["matricule", "annee", "mois", "nb_heures_sup", "nb_jours_travailles"], pt_rows)

    print("Insertion historique_responsable...")
    bulk_insert(
        conn, "historique_responsable", ["matricule", "responsable_matricule", "date_debut", "date_fin"], hr_rows
    )

    print("Insertion sanctions...")
    bulk_insert(
        conn, "sanctions", ["matricule", "type_sanction", "date_sanction", "motif", "gravite", "annee"], sanc_rows
    )

    conn.close()
    print("\n✅ Seed terminé:")
    print(f"  Employés      : {len(emp_rows)}")
    print(f"  Absences      : {len(abs_rows)}")
    print(f"  Éval.         : {len(eval_rows)}")
    print(f"  Congés        : {len(cng_rows)}")
    print(f"  Formations    : {len(form_rows)}")
    print(f"  Missions      : {len(mis_rows)}")
    print(f"  Mobilités     : {len(mob_rows)}")
    print(f"  Diplômes      : {len(dip_rows)}")
    print(f"  Pointage      : {len(pt_rows)}")
    print(f"  Hist. Resp.   : {len(hr_rows)}")
    print(f"  Sanctions     : {len(sanc_rows)}")


if __name__ == "__main__":
    main()
