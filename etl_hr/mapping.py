"""
Mapping Excel (format BOA standard)  →  PostgreSQL.

Le fichier Excel uploadé doit contenir UNE SHEET PAR TABLE DB.
Le nom de la sheet = nom de la table DB.
Les colonnes Excel = noms de colonnes DB exactement.

Spec par sheet :
  - table        : table cible (= nom de la sheet par convention)
  - header_row   : ligne d'en-têtes (0 = première ligne — format standard)
  - skip_rows    : (optionnel) lignes à sauter après l'en-tête
  - upsert_key   : (optionnel) colonne pour UPSERT — sinon INSERT DO NOTHING
"""

# ─── 11 tables DB couvertes ─────────────────────────────────────────────────
SHEET_MAPPINGS = {
    # ── Parent : employés (UPSERT sur matricule) ────────────────────────────
    "employes": {
        "table": "employes",
        "header_row": 0,
        "upsert_key": "matricule",
    },
    # ── Enfants : INSERT ON CONFLICT DO NOTHING ────────────────────────────
    "absences": {"table": "absences", "header_row": 0},
    "conges": {"table": "conges", "header_row": 0},
    "evaluations": {"table": "evaluations", "header_row": 0},
    "formations": {"table": "formations", "header_row": 0},
    "missions": {"table": "missions", "header_row": 0},
    "mobilites": {"table": "mobilites", "header_row": 0},
    "diplomes": {"table": "diplomes", "header_row": 0},
    "pointage": {"table": "pointage", "header_row": 0},
    "historique_responsable": {"table": "historique_responsable", "header_row": 0},
    "sanctions": {"table": "sanctions", "header_row": 0},
}


# Ordre d'insertion FK-safe (parent d'abord)
INSERTION_ORDER = [
    "employes",
    "absences",
    "conges",
    "evaluations",
    "formations",
    "missions",
    "mobilites",
    "diplomes",
    "pointage",
    "historique_responsable",
    "sanctions",
]


# Sheets explicitement ignorées (docs)
IGNORED_SHEETS: dict[str, str] = {}


def get_target_tables() -> list:
    """Retourne la liste des tables DB cibles, dans l'ordre FK-safe."""
    return [SHEET_MAPPINGS[s]["table"] for s in INSERTION_ORDER if s in SHEET_MAPPINGS]
