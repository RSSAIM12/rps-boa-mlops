"""
Génère un fichier Excel de démo au format BOA standard :
  - 1 sheet par table PostgreSQL (nom de sheet = nom de table)
  - Colonnes = colonnes DB exactes
  - Format Excel propre : ligne 0 = headers, ligne 1+ = data

Tables couvertes (11) :
  employes, absences, conges, evaluations, formations, missions,
  mobilites, diplomes, pointage, historique_responsable, sanctions

Usage :
  python -m etl_hr.generate_demo_excel
  python -m etl_hr.generate_demo_excel --n-active 4661 --out demo.xlsx
"""

from __future__ import annotations

import argparse
import random
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook

SEED = 42
random.seed(SEED)

# ─── Référentiels réalistes ─────────────────────────────────────────────────
VILLES = [
    "Casablanca",
    "Rabat",
    "Marrakech",
    "Fès",
    "Tanger",
    "Agadir",
    "Meknès",
    "Oujda",
    "Kénitra",
    "Tétouan",
    "El Jadida",
    "Safi",
]

POLES = ["BFI", "Banque de Détail", "Risques", "Finance", "RH", "IT & Digital", "Conformité", "Marketing"]

DIRECTIONS = [
    "Direction Commerciale",
    "Direction Financière",
    "Direction Risques",
    "Direction Capital Humain",
    "Direction Systèmes d'Information",
    "Direction Audit",
]

POSTES = [
    "Chargé Clientèle Particuliers",
    "Conseiller Pro",
    "Directeur Agence",
    "Analyste Crédit",
    "Gestionnaire Back-Office",
    "Caissier",
    "Comptable",
    "Resp. Conformité",
    "Auditeur Interne",
    "Chef de Projet IT",
    "Data Analyst",
    "Resp. RH",
    "Gestionnaire Paie",
    "Chargé Marketing",
    "Trésorier",
]

QUALIFICATIONS = ["E1", "E2", "E3", "M1", "M2", "M3", "C1", "C2"]
CLASSIFICATIONS = ["Cadre", "Maîtrise", "Employé"]
SITUATIONS = ["Célibataire", "Marié", "Divorcé", "Veuf"]
NIVEAUX = ["Bac", "Bac+2", "Bac+3", "Bac+5"]
CONTRATS = ["CDI", "CDI", "CDI", "CDI", "CDD", "Stage", "Interim"]
RESEAU_SIEGE = ["Siège", "Réseau"]
TYPES_UO = ["Agence", "Direction", "Service"]

PRENOMS_H = [
    "Mohamed",
    "Ahmed",
    "Youssef",
    "Hassan",
    "Karim",
    "Omar",
    "Said",
    "Rachid",
    "Khalid",
    "Amine",
    "Reda",
    "Yassine",
    "Hicham",
    "Adil",
    "Tarik",
]
PRENOMS_F = [
    "Fatima",
    "Aicha",
    "Khadija",
    "Salma",
    "Sara",
    "Naima",
    "Latifa",
    "Nadia",
    "Hanane",
    "Imane",
    "Souad",
    "Asma",
    "Meryem",
    "Houda",
    "Samira",
]
NOMS = [
    "Alami",
    "Bennani",
    "Chraibi",
    "Daoudi",
    "El Fassi",
    "Filali",
    "Ghazi",
    "Haddad",
    "Idrissi",
    "Jaber",
    "Khattabi",
    "Lahlou",
    "Mansouri",
    "Naciri",
    "Ouazzani",
    "Qadiri",
    "Rahmouni",
    "Sebti",
    "Tazi",
    "Yacoubi",
    "Zerouali",
]

MOTIFS_SORTIE_NORMAL = ["Démission", "Démission - Opportunité", "Retraite", "Licenciement", "Fin CDD"]
MOTIFS_SORTIE_RPS = "Démission - RPS"
# 30% des partis = motif RPS (signal d'entraînement fort pour le modèle)
RPS_LEAVER_RATIO = 0.30

MOTIF_CODES = ["MAI", "MAI", "MAI", "IRR", "ACT", "CSS", "ALL", "MAT"]
MOTIFS_ABSENCE = {
    "MAI": "Maladie",
    "IRR": "Injustifiée",
    "ACT": "Accident Travail",
    "CSS": "Congé Spécial",
    "ALL": "Autre",
    "MAT": "Maternité",
}

POTENTIELS = ["Faible", "Moyen", "Moyen", "Élevé", "Élevé", "Très Élevé"]
SOUHAITS = [
    "Évolution rapide",
    "Mobilité géographique",
    "Spécialisation technique",
    "Management",
    "Mobilité internationale",
    "Statu quo",
]

FORMATIONS = [
    "Excel avancé",
    "Lutte anti-blanchiment",
    "Gestion du stress",
    "Leadership",
    "Analyse crédit",
    "Conformité réglementaire",
    "Python pour la finance",
    "Power BI",
    "Gestion de projet Agile",
    "Communication interpersonnelle",
    "Risque opérationnel",
]
CAT_FORMATION = ["Montée en compétences", "Réglementaire", "Soft Skills", "Technique"]
STATUTS_FORM = ["Terminé", "Terminé", "Terminé", "En cours", "Absent"]

MISSIONS_TYPES = [
    "Audit interne",
    "Formation externe",
    "Salon professionnel",
    "Mission commerciale",
    "Inspection agence",
]
MISSIONS_LIEUX = ["Paris", "Dakar", "Abidjan", "Tunis", "Dubai", "Casablanca", "Rabat"]

DIPLOMES_LISTE = [
    ("Bac", "Bac", ["Sciences Math", "Sciences Éco"]),
    ("Bac+2", "DUT/BTS", ["Comptabilité", "Banque", "Informatique"]),
    ("Bac+3", "Licence", ["Économie", "Finance", "Gestion", "Informatique"]),
    ("Bac+5", "Master/MBA", ["Finance", "Banque", "Audit", "Data Science"]),
    ("Doctorat", "PhD", ["Économie", "Mathématiques Appliquées"]),
]
ETABLISSEMENTS = [
    "ENCG",
    "ISCAE",
    "Université Hassan II",
    "Université Mohammed V",
    "ESCA",
    "EHTP",
    "INPT",
    "Al Akhawayn",
]

TYPES_SANCTION = ["Avertissement", "Avertissement", "Blâme", "Mise à pied", "Rappel à l'ordre"]
MOTIFS_SANCTION = [
    "Retards répétés",
    "Insubordination",
    "Absences non justifiées",
    "Non-respect des procédures",
    "Conflit avec un collègue",
    "Manquement à l'obligation de discrétion",
]


# ─── Helpers ────────────────────────────────────────────────────────────────
def _matricule(i: int) -> str:
    return f"M{i:05d}"


def _rand_date(start: date, end: date) -> date:
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, max(1, delta)))


# ─── Configuration profils RPS ──────────────────────────────────────────────
# ~10% des actifs auront un profil RPS empilé (signal détectable par le modèle)
AT_RISK_RATIO = 0.10
AT_RISK_IDS: set[int] = set()
RPS_LEAVER_IDS: set[int] = set()


def _is_at_risk(emp_id: int) -> bool:
    return emp_id in AT_RISK_IDS


# ─── Générateurs par table ──────────────────────────────────────────────────
def gen_employes(n: int, leavers_ratio: float = 0.10) -> list[dict]:
    """Génère N employés (actifs + partis) avec colonnes DB exactes.

    Définit AT_RISK_IDS pour empiler patterns RPS :
      - ~10% des actifs (signal pour prédiction future)
      - 30% des partis = motif RPS (signal d'entraînement clair)
    """
    global AT_RISK_IDS, RPS_LEAVER_IDS
    rows = []
    n_leavers = int(n * leavers_ratio)
    leaver_ids = set(random.sample(range(1, n + 1), n_leavers))

    # 30% des partis = RPS-motivés → leur empiler des patterns RPS
    RPS_LEAVER_IDS = set(random.sample(list(leaver_ids), int(len(leaver_ids) * RPS_LEAVER_RATIO)))

    # ~10% des actifs = profils à risque (futurs candidats au départ)
    active_ids = [i for i in range(1, n + 1) if i not in leaver_ids]
    at_risk_actifs = set(random.sample(active_ids, int(len(active_ids) * AT_RISK_RATIO)))

    # AT_RISK_IDS = profils RPS (actifs + partis RPS) → générateurs enfants empilent patterns
    AT_RISK_IDS = at_risk_actifs | RPS_LEAVER_IDS

    for i in range(1, n + 1):
        sexe = random.choice(["H", "F"])
        prenom = random.choice(PRENOMS_H if sexe == "H" else PRENOMS_F)
        nom = random.choice(NOMS)
        date_naissance = _rand_date(date(1965, 1, 1), date(2002, 12, 31))
        date_entree = _rand_date(date(2005, 1, 1), date(2024, 6, 30))
        anciennete = round((date(2026, 5, 1) - date_entree).days / 365.25, 2)

        is_leaver = i in leaver_ids
        if is_leaver:
            date_sortie = _rand_date(date_entree + timedelta(days=180), date(2026, 4, 30))
            if i in RPS_LEAVER_IDS:
                mot_sortie = MOTIFS_SORTIE_RPS
                attrition_psy = 1
            else:
                mot_sortie = random.choice(MOTIFS_SORTIE_NORMAL)
                attrition_psy = 0
            attrition = 1
            annee_depart = date_sortie.year
        else:
            date_sortie = None
            mot_sortie = None
            attrition = 0
            attrition_psy = 0
            annee_depart = None

        rows.append(
            {
                "matricule": _matricule(i),
                "nom_naissance": nom,
                "prenom": prenom,
                "sexe": sexe,
                "date_naissance": date_naissance,
                "situation_familiale": random.choice(SITUATIONS),
                "nb_enfants": random.choices([0, 1, 2, 3, 4], weights=[30, 25, 25, 15, 5])[0],
                "niveau_etudes": random.choices(NIVEAUX, weights=[10, 25, 35, 30])[0],
                "identifiant_emploi": f"EMP{random.randint(100, 999)}",
                "poste": random.choice(POSTES),
                "unite_organisat": f"Unité-{random.randint(1, 50)}",
                "niveau_pole": random.choice(POLES),
                "niveau_direction": random.choice(DIRECTIONS),
                "id_departement": f"DEPT{random.randint(1, 40):03d}",
                "hier_pole": random.choice(POLES),
                "hier_direction": random.choice(DIRECTIONS),
                "hier_departement": f"Dept-{random.randint(1, 40)}",
                "hier_division": f"Div-{random.randint(1, 100)}",
                "hier_service": f"Service-{random.choice(VILLES)}",
                "hier_type_uo": random.choice(TYPES_UO),
                "hier_reseau_siege": random.choice(RESEAU_SIEGE),
                "ville_residence": random.choice(VILLES),
                "type_contrat": random.choice(CONTRATS),
                "qualification": random.choice(QUALIFICATIONS),
                "classification": random.choice(CLASSIFICATIONS),
                "echelon": random.randint(1, 12),
                "date_entree": date_entree,
                "anciennete_ans": anciennete,
                "salaire_brut_mad": random.randint(8000, 45000),
                "date_sortie_adm": date_sortie,
                "mot_situation_sortie": mot_sortie,
                "attrition": attrition,
                "attrition_psy": attrition_psy,
                "annee_depart": annee_depart,
            }
        )
    return rows


def gen_absences(n_emp: int, avg_per_emp: float = 2.5) -> list[dict]:
    """Absences — profils à risque ont 4x plus d'absences + 40% cert psy."""
    rows = []
    # Génère d'abord les absences "normales" pour tous
    n_normal = int(n_emp * avg_per_emp)
    for _ in range(n_normal):
        i = random.randint(1, n_emp)
        rows.append(_make_absence(i, at_risk=False))
    # Puis empile beaucoup d'absences PSY pour les profils à risque
    for emp_id in AT_RISK_IDS:
        n_extra = random.randint(4, 9)  # 4-9 absences supplémentaires
        for _ in range(n_extra):
            rows.append(_make_absence(emp_id, at_risk=True))
    return rows


def _make_absence(emp_id: int, at_risk: bool) -> dict:
    debut = _rand_date(date(2024, 1, 1), date(2026, 4, 30))
    if at_risk:
        duree = random.choices([3, 5, 7, 10, 14, 21], weights=[15, 25, 25, 20, 10, 5])[0]
        code = random.choices(["MAI", "IRR", "MAI"], weights=[60, 20, 20])[0]
        cert_psy = 1 if (code == "MAI" and random.random() < 0.40) else 0  # 40% cert psy !
        nb_retards = random.randint(3, 8)
    else:
        duree = random.choices([1, 2, 3, 5, 7, 10], weights=[35, 25, 15, 10, 10, 5])[0]
        code = random.choice(MOTIF_CODES)
        cert_psy = 1 if (code == "MAI" and random.random() < 0.03) else 0
        nb_retards = random.randint(0, 3)
    return {
        "matricule": _matricule(emp_id),
        "date_debut": debut,
        "date_fin": debut + timedelta(days=duree - 1),
        "motif_absence": MOTIFS_ABSENCE[code],
        "motif_code": code,
        "nombre_jours": duree,
        "type_justificatif": "Certificat médical" if code == "MAI" else "Déclaration",
        "retard_matin": random.choices([0, 0, 0, 1], weights=[70, 15, 10, 5])[0],
        "nb_retards_mois": nb_retards,
        "cert_psy": cert_psy,
        "annee": debut.year,
        "unite_organisat": f"Unité-{random.randint(1, 50)}",
        "identifiant_emploi": f"EMP{random.randint(100, 999)}",
    }


def gen_conges(n_emp: int) -> list[dict]:
    """Soldes annuels — 1 ligne par employé par année active."""
    rows = []
    for i in range(1, n_emp + 1):
        for annee in [2024, 2025]:
            total = random.choice([22, 24, 26, 30])
            rows.append(
                {
                    "matricule": _matricule(i),
                    "annee": annee,
                    "droits_restants_n": random.randint(0, total),
                    "total_solde": total,
                }
            )
    return rows


def gen_evaluations(n_emp: int) -> list[dict]:
    """Évaluations — profils RPS ont notes < 2.5 + écart auto/N+1 important."""
    rows = []
    for i in range(1, n_emp + 1):
        at_risk = _is_at_risk(i)
        for annee in [2024, 2025]:
            if at_risk:
                # Note basse + écart fort = signal "déséquilibre effort/récompense"
                n1 = round(random.uniform(1.5, 2.7), 2)
                # auto-éval bcp plus haute que N+1 → ressenti d'injustice
                auto = round(min(5, n1 + random.uniform(0.8, 2.0)), 2)
                potentiel = "Faible"
            else:
                n1 = round(random.uniform(2.8, 4.8), 2)
                auto = round(min(5, max(0, n1 + random.uniform(-0.5, 0.5))), 2)
                potentiel = random.choice(POTENTIELS)
            rows.append(
                {
                    "matricule": _matricule(i),
                    "annee": annee,
                    "auto_evaluation": auto,
                    "note_n1": n1,
                    "note_n2": round(min(5, max(0, n1 + random.uniform(-0.3, 0.3))), 2),
                    "potentiel": potentiel,
                    "souhait_moyen_terme": random.choice(SOUHAITS),
                    "ecart_auto_n1": round(auto - n1, 2),
                }
            )
    return rows


def gen_formations(n_emp: int, avg_per_emp: float = 0.7) -> list[dict]:
    """Formations — profils RPS ont ZÉRO formation (absence de ressources)."""
    rows = []
    # Cibler uniquement les NON à risque (profils RPS = aucune formation)
    eligible = [i for i in range(1, n_emp + 1) if not _is_at_risk(i)]
    n_total = int(len(eligible) * (avg_per_emp / 0.9))  # ajuste pour densité similaire
    for _ in range(n_total):
        i = random.choice(eligible)
        debut = _rand_date(date(2024, 1, 1), date(2026, 3, 30))
        duree = random.randint(1, 5)
        rows.append(
            {
                "matricule": _matricule(i),
                "titre": random.choice(FORMATIONS),
                "categorie": random.choice(CAT_FORMATION),
                "date_debut": debut,
                "date_fin": debut + timedelta(days=duree - 1),
                "statut": random.choice(STATUTS_FORM),
                "heures": duree * 7,
            }
        )
    return rows


def gen_missions(n_emp: int, avg_per_emp: float = 0.3) -> list[dict]:
    rows = []
    n_total = int(n_emp * avg_per_emp)
    for _ in range(n_total):
        i = random.randint(1, n_emp)
        debut = _rand_date(date(2024, 1, 1), date(2026, 4, 30))
        rows.append(
            {
                "matricule": _matricule(i),
                "date_debut": debut,
                "date_fin": debut + timedelta(days=random.randint(1, 7)),
                "lieu_mission": random.choice(MISSIONS_LIEUX),
                "nature_mission": random.choice(MISSIONS_TYPES),
                "montant_total": random.randint(2000, 25000),
            }
        )
    return rows


def gen_mobilites(n_emp: int, ratio: float = 0.18) -> list[dict]:
    rows = []
    n_total = int(n_emp * ratio)
    for _ in range(n_total):
        i = random.randint(1, n_emp)
        rows.append(
            {
                "matricule": _matricule(i),
                "date_debut": _rand_date(date(2022, 1, 1), date(2026, 4, 30)),
                "poste_dest": random.choice(POSTES),
                "unite_dest": f"Unité-{random.randint(1, 50)}",
            }
        )
    return rows


def gen_diplomes(n_emp: int) -> list[dict]:
    rows = []
    for i in range(1, n_emp + 1):
        niveau, dipl, specs = random.choice(DIPLOMES_LISTE)
        rows.append(
            {
                "matricule": _matricule(i),
                "niveau": niveau,
                "diplome": dipl,
                "specialite": random.choice(specs),
                "etablissement": random.choice(ETABLISSEMENTS),
                "date_obtention": _rand_date(date(1990, 6, 1), date(2022, 7, 31)),
            }
        )
    return rows


def gen_pointage(n_emp: int) -> list[dict]:
    """Pointage — profils RPS = surcharge horaire chronique (40-65h sup/mois)."""
    rows = []
    for i in range(1, n_emp + 1):
        at_risk = _is_at_risk(i)
        for annee in [2024, 2025]:
            for mois in range(1, 13):
                if at_risk:
                    # Surcharge chronique : 40-65h sup/mois (>p75 attendu)
                    hsup = round(random.uniform(40, 65), 1)
                else:
                    # Normal : 0-25h sup (uniforme bas)
                    hsup = round(random.uniform(0, 25), 1)
                rows.append(
                    {
                        "matricule": _matricule(i),
                        "annee": annee,
                        "mois": mois,
                        "nb_heures_sup": hsup,
                        "nb_jours_travailles": random.randint(18, 22),
                    }
                )
    return rows


def gen_historique_responsable(n_emp: int, avg_per_emp: float = 1.5) -> list[dict]:
    """Historique manager — profils RPS ont 3-5 changements en 3 ans (instabilité)."""
    rows = []
    for i in range(1, n_emp + 1):
        at_risk = _is_at_risk(i)
        if at_risk:
            n_managers = random.choices([3, 4, 5], weights=[40, 40, 20])[0]
            current = _rand_date(date(2023, 1, 1), date(2023, 6, 30))  # 3 ans seulement
        else:
            n_managers = random.choices([1, 2, 3], weights=[60, 30, 10])[0]
            current = _rand_date(date(2015, 1, 1), date(2020, 12, 31))
        for k in range(n_managers):
            if k == n_managers - 1:
                fin = None
            elif at_risk:
                fin = current + timedelta(days=random.randint(180, 365))  # changements rapides
            else:
                fin = current + timedelta(days=random.randint(365, 1095))
            rows.append(
                {
                    "matricule": _matricule(i),
                    "responsable_matricule": _matricule(random.randint(1, n_emp)),
                    "date_debut": current,
                    "date_fin": fin,
                }
            )
            if fin:
                current = fin + timedelta(days=1)
    return rows


def gen_sanctions(n_emp: int, rate: float = 0.02) -> list[dict]:
    """Sanctions — 2% pour la population normale + 40% pour les profils à risque."""
    rows = []
    # Sanctions normales (rares)
    n_normal = int(n_emp * rate)
    for _ in range(n_normal):
        i = random.randint(1, n_emp)
        rows.append(_make_sanction(i, at_risk=False))
    # Sanctions sur les profils à risque (40% en ont 1-2)
    for emp_id in AT_RISK_IDS:
        if random.random() < 0.40:
            for _ in range(random.randint(1, 2)):
                rows.append(_make_sanction(emp_id, at_risk=True))
    return rows


def _make_sanction(emp_id: int, at_risk: bool) -> dict:
    d = _rand_date(date(2024, 1, 1), date(2026, 4, 30))
    if at_risk:
        type_s = random.choices(TYPES_SANCTION, weights=[20, 20, 30, 20, 10])[0]
        gravite = random.choices([2, 3], weights=[40, 60])[0]
    else:
        type_s = random.choices(TYPES_SANCTION, weights=[50, 30, 10, 5, 5])[0]
        gravite = random.choices([1, 2, 3], weights=[70, 25, 5])[0]
    return {
        "matricule": _matricule(emp_id),
        "type_sanction": type_s,
        "date_sanction": d,
        "motif": random.choice(MOTIFS_SANCTION),
        "gravite": gravite,
        "annee": d.year,
    }


# ─── Écriture Excel : format propre (header row 0, data row 1+) ─────────────
def _write_sheet(wb: Workbook, name: str, rows: list[dict]) -> None:
    ws = wb.create_sheet(title=name[:31])
    if not rows:
        return
    cols = list(rows[0].keys())
    for c, col_name in enumerate(cols, start=1):
        ws.cell(row=1, column=c, value=col_name)
    for r, row in enumerate(rows, start=2):
        for c, col_name in enumerate(cols, start=1):
            ws.cell(row=r, column=c, value=row.get(col_name))


def build_workbook(n_active: int, output: Path) -> None:
    print(f"Generation de {n_active} employes...")

    emp_rows = gen_employes(n_active)
    abs_rows = gen_absences(n_active)
    cng_rows = gen_conges(n_active)
    eval_rows = gen_evaluations(n_active)
    form_rows = gen_formations(n_active)
    miss_rows = gen_missions(n_active)
    mob_rows = gen_mobilites(n_active)
    dipl_rows = gen_diplomes(n_active)
    pt_rows = gen_pointage(n_active)
    hist_rows = gen_historique_responsable(n_active)
    sanc_rows = gen_sanctions(n_active)

    wb = Workbook()
    wb.remove(wb.active)
    _write_sheet(wb, "employes", emp_rows)
    _write_sheet(wb, "absences", abs_rows)
    _write_sheet(wb, "conges", cng_rows)
    _write_sheet(wb, "evaluations", eval_rows)
    _write_sheet(wb, "formations", form_rows)
    _write_sheet(wb, "missions", miss_rows)
    _write_sheet(wb, "mobilites", mob_rows)
    _write_sheet(wb, "diplomes", dipl_rows)
    _write_sheet(wb, "pointage", pt_rows)
    _write_sheet(wb, "historique_responsable", hist_rows)
    _write_sheet(wb, "sanctions", sanc_rows)

    output.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output)

    print(f"\nFichier cree : {output}")
    summary = [
        ("employes", emp_rows),
        ("absences", abs_rows),
        ("conges", cng_rows),
        ("evaluations", eval_rows),
        ("formations", form_rows),
        ("missions", miss_rows),
        ("mobilites", mob_rows),
        ("diplomes", dipl_rows),
        ("pointage", pt_rows),
        ("historique_responsable", hist_rows),
        ("sanctions", sanc_rows),
    ]
    total = 0
    for name, rs in summary:
        print(f"  {name:<25} : {len(rs):>7} lignes")
        total += len(rs)
    print(f"  {'TOTAL':<25} : {total:>7} lignes")


def main() -> int:
    p = argparse.ArgumentParser(description="Genere un fichier Excel HR de demo (format BOA standard)")
    p.add_argument("--n-active", type=int, default=4661, help="Nombre d'employes (default: 4661)")
    p.add_argument(
        "--out",
        default="etl_hr/demo_data/HR_DEMO_2026-05.xlsx",
        help="Chemin de sortie",
    )
    args = p.parse_args()
    build_workbook(args.n_active, Path(args.out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
