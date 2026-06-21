"""
Génère un Excel mensuel pour les 4661 employés existants
avec uniquement les NOUVELLES données du mois (absences, pointage, formations,
sanctions, changements de responsable).

⚠️ Les noms de colonnes correspondent EXACTEMENT au schéma PostgreSQL
   (init_scripts/init_db.sql), pour un import direct via la page « Import HR ».

Usage:
    python -m etl_hr.generate_monthly_excel --month 2026-07
    python -m etl_hr.generate_monthly_excel --month 2026-07 --output HR_MONTHLY_2026-07.xlsx
"""

import argparse
import random
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook

# ─── Constants ──────────────────────────────────────────────────────────────
N_EMPLOYEES = 4661

# Motifs d'absence (motif_code → libellé) — alignés sur les données BOA
MOTIFS_ABSENCE = {
    "MAI": "Maladie",
    "MAT": "Maternité",
    "MAN": "Maladie non professionnelle",
    "MDP": "Maladie de longue durée",
    "EVE": "Événement familial",
    "IRR": "Absence irrégulière",
    "ATR": "Accident de travail",
    "AUT": "Autre",
}
MOTIF_CODES = list(MOTIFS_ABSENCE.keys())
# Poids réalistes : la maladie domine, l'irrégulier et le MDP sont rares
MOTIF_WEIGHTS = [40, 8, 15, 4, 10, 6, 5, 12]

CAT_FORMATION = ["Technique", "Management", "Soft Skills", "Conformité", "Bureautique"]
TITRES_FORMATION = [
    "Excel avancé",
    "Management d'équipe",
    "Cybersécurité",
    "Communication",
    "Lean Six Sigma",
    "Lutte anti-blanchiment",
    "Relation client",
    "Leadership",
]
TYPES_SANCTION = ["Avertissement", "Blâme", "Mise à pied", "Rappel à l'ordre"]
MOTIFS_SANCTION = [
    "Retards répétés",
    "Insubordination",
    "Absences non justifiées",
    "Non-respect des procédures",
]


def _matricule(i: int) -> str:
    return f"M{i:05d}"


def _rand_date_in_month(year: int, month: int) -> date:
    """Date aléatoire dans le mois donné."""
    if month == 12:
        last_day = 31
    else:
        last_day = (date(year, month + 1, 1) - timedelta(days=1)).day
    return date(year, month, random.randint(1, last_day))


# ─── Générateurs (données mensuelles uniquement) ────────────────────────────
def gen_absences_monthly(year: int, month: int) -> list[dict]:
    """~5 % des employés ont une absence ce mois — colonnes = table `absences`."""
    rows = []
    n_absent = int(N_EMPLOYEES * 0.05)
    for emp_id in random.sample(range(1, N_EMPLOYEES + 1), n_absent):
        debut = _rand_date_in_month(year, month)
        duree = random.choices([1, 2, 3, 5, 7, 10, 15], weights=[35, 25, 15, 10, 8, 5, 2])[0]
        code = random.choices(MOTIF_CODES, weights=MOTIF_WEIGHTS)[0]
        # certificat psychiatrique : rare, surtout sur maladie longue durée
        cert_psy = 1 if (code in ("MAI", "MDP", "MAN") and random.random() < 0.06) else 0
        rows.append(
            {
                "matricule": _matricule(emp_id),
                "date_debut": debut,
                "date_fin": debut + timedelta(days=duree - 1),
                "motif_absence": MOTIFS_ABSENCE[code],
                "motif_code": code,
                "nombre_jours": duree,
                "type_justificatif": "Certificat médical" if code in ("MAI", "MDP", "MAN", "ATR") else "Déclaration",
                "retard_matin": random.choices([0, 1], weights=[85, 15])[0],
                "nb_retards_mois": random.randint(0, 3),
                "cert_psy": cert_psy,
                "annee": year,
                "unite_organisat": f"Unité-{random.randint(1, 50)}",
                "identifiant_emploi": f"EMP{random.randint(100, 999)}",
            }
        )
    return rows


def gen_pointage_monthly(year: int, month: int) -> list[dict]:
    """Pointage du mois pour TOUS les employés actifs — colonnes = table `pointage`."""
    rows = []
    for i in range(1, N_EMPLOYEES + 1):
        hsup = random.choices([0, 5, 10, 15, 20, 30, 40], weights=[40, 25, 15, 10, 6, 3, 1])[0]
        rows.append(
            {
                "matricule": _matricule(i),
                "annee": year,
                "mois": month,  # INTEGER 1..12
                "nb_heures_sup": float(hsup),
                "nb_jours_travailles": random.randint(18, 22),
            }
        )
    return rows


def gen_formations_monthly(year: int, month: int) -> list[dict]:
    """~8 % des employés suivent une formation ce mois — colonnes = table `formations`."""
    rows = []
    n_form = int(N_EMPLOYEES * 0.08)
    for emp_id in random.sample(range(1, N_EMPLOYEES + 1), n_form):
        debut = _rand_date_in_month(year, month)
        rows.append(
            {
                "matricule": _matricule(emp_id),
                "titre": random.choice(TITRES_FORMATION),
                "categorie": random.choice(CAT_FORMATION),
                "date_debut": debut,
                "date_fin": debut + timedelta(days=random.randint(1, 5)),
                "statut": random.choices(["Réalisé", "Absent"], weights=[92, 8])[0],
                "heures": random.randint(4, 40),
            }
        )
    return rows


def gen_sanctions_monthly(year: int, month: int) -> list[dict]:
    """Très rares — ~0.3 % des employés — colonnes = table `sanctions`."""
    rows = []
    n_sanc = max(1, int(N_EMPLOYEES * 0.003))
    for emp_id in random.sample(range(1, N_EMPLOYEES + 1), n_sanc):
        rows.append(
            {
                "matricule": _matricule(emp_id),
                "type_sanction": random.choice(TYPES_SANCTION),
                "date_sanction": _rand_date_in_month(year, month),
                "motif": random.choice(MOTIFS_SANCTION),
                "gravite": random.randint(1, 3),
                "annee": year,
            }
        )
    return rows


def gen_historique_responsable_monthly(year: int, month: int) -> list[dict]:
    """~2 % des employés changent de responsable — colonnes = table `historique_responsable`."""
    rows = []
    n_chgt = int(N_EMPLOYEES * 0.02)
    for emp_id in random.sample(range(1, N_EMPLOYEES + 1), n_chgt):
        debut = _rand_date_in_month(year, month)
        rows.append(
            {
                "matricule": _matricule(emp_id),
                "responsable_matricule": _matricule(random.randint(1, 200)),
                "date_debut": debut,
                "date_fin": None,
            }
        )
    return rows


# ─── Excel writer ───────────────────────────────────────────────────────────
def _write_sheet(wb: Workbook, name: str, rows: list[dict]) -> None:
    ws = wb.create_sheet(title=name[:31])
    if not rows:
        ws.append(["matricule"])
        return
    headers = list(rows[0].keys())
    ws.append(headers)
    for r in rows:
        ws.append([r.get(h) for h in headers])


def build_workbook(year: int, month: int, output: Path) -> None:
    # graine dépendante du mois → données différentes chaque mois, mais reproductibles
    random.seed(year * 100 + month)

    wb = Workbook()
    wb.remove(wb.active)

    abs_rows = gen_absences_monthly(year, month)
    pt_rows = gen_pointage_monthly(year, month)
    form_rows = gen_formations_monthly(year, month)
    sanc_rows = gen_sanctions_monthly(year, month)
    hist_rows = gen_historique_responsable_monthly(year, month)

    _write_sheet(wb, "absences", abs_rows)
    _write_sheet(wb, "pointage", pt_rows)
    _write_sheet(wb, "formations", form_rows)
    _write_sheet(wb, "sanctions", sanc_rows)
    _write_sheet(wb, "historique_responsable", hist_rows)

    output.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output)

    print(f"\n[OK] Fichier genere : {output}")
    print(f"   absences               : {len(abs_rows):>5} lignes")
    print(f"   pointage               : {len(pt_rows):>5} lignes")
    print(f"   formations             : {len(form_rows):>5} lignes")
    print(f"   sanctions              : {len(sanc_rows):>5} lignes")
    print(f"   historique_responsable : {len(hist_rows):>5} lignes")
    total = len(abs_rows) + len(pt_rows) + len(form_rows) + len(sanc_rows) + len(hist_rows)
    print(f"   TOTAL                  : {total:>5} lignes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Genere un Excel mensuel pour les 4661 employes")
    parser.add_argument("--month", default="2026-07", help="Mois cible au format YYYY-MM")
    parser.add_argument("--output", default=None, help="Chemin du fichier Excel de sortie")
    args = parser.parse_args()

    y, m = map(int, args.month.split("-"))
    out = Path(args.output) if args.output else Path(f"HR_MONTHLY_{args.month}.xlsx")
    build_workbook(y, m, out)
