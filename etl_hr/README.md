# ETL HR — Ingestion mensuelle Excel BOA → PostgreSQL

Pipeline ETL CLI pour charger les exports HR Access (Excel) dans la base PostgreSQL
du projet RPS BOA, **sans modifier le schéma existant**.

---

## Sommaire

- [Installation](#installation)
- [Configuration](#configuration)
- [Format du fichier Excel attendu](#format-du-fichier-excel-attendu)
- [Sheets traitées / ignorées](#sheets-traitées--ignorées)
- [Mapping Excel → DB](#mapping-excel--db)
- [Utilisation CLI](#utilisation-cli)
- [Workflow mensuel recommandé](#workflow-mensuel-recommandé)
- [Architecture](#architecture)
- [Troubleshooting](#troubleshooting)

---

## Installation

Toutes les dépendances sont déjà dans le `requirements.txt` du projet :

```bash
pip install -r requirements.txt
```

Aucune dépendance supplémentaire requise. Le package utilise :
`pandas`, `openpyxl`, `sqlalchemy`, `psycopg2-binary`, `python-dotenv`, `tabulate`.

---

## Configuration

L'ETL lit la config PostgreSQL depuis le `.env` à la racine du projet :

```env
POSTGRES_USER=rps_user
POSTGRES_PASSWORD=rps_secure_2024
POSTGRES_DB=rps_db
POSTGRES_HOST=postgres          # nom Docker
POSTGRES_HOST_LOCAL=localhost   # (optionnel) override pour CLI hors Docker
POSTGRES_PORT=5432
```

Le host `postgres` (nom de service Docker) est automatiquement remplacé par
`localhost` quand on lance la CLI en dehors du conteneur.

---

## Format du fichier Excel attendu

Le fichier exporté depuis HR Access doit suivre cette structure par sheet :

| Ligne | Contenu                              |
|------:|--------------------------------------|
|     1 | Titre de la sheet                    |
|     2 | (vide)                               |
|     3 | **En-têtes des colonnes**            |
|     4 | Exemple de format (ignoré par l'ETL) |
|   5+  | **Données**                          |

Convention dans `mapping.py` : `header_row=2` (index 0-based) + `skip_rows=[3]`.

---

## Sheets traitées / ignorées

### ✅ Traitées (5 sheets)

| Sheet Excel | Table DB    | Notes                                            |
|-------------|-------------|--------------------------------------------------|
| `Active`    | `employes`  | `attrition=0` injecté                            |
| `DÉPARTS`   | `employes`  | UPSERT : `attrition=1`, `attrition_psy` dérivé   |
| `Absence`   | `absences`  | `motif_code` dérivé (MAI/IRR/ACT/CSS/ALL)        |
| `Evaluation`| `evaluations`| Notes /20 → /5 (divisées par 4)                 |
| `Sanction`  | `sanctions` | `gravite` mappé enum → int (1/2/3)               |

### ⏭️ Ignorées (5 sheets)

| Sheet         | Raison                                                              |
|---------------|---------------------------------------------------------------------|
| `Pointage`    | Excel = retards journaliers, DB = agrégat mensuel (mismatch)        |
| `Conge`       | DB ne stocke que `droits_restants_n` (1 ligne/an, structure trop simple) |
| `Certificats` | Aucune table DB dédiée                                              |
| `ENTITÉ`      | Référentiel hiérarchique — déjà présent dans `employes.hier_*`      |
| `Credit`      | Aucune table DB dédiée                                              |

Pour activer une sheet ignorée, il faudra **étendre le schéma DB** d'abord,
puis l'ajouter dans `etl_hr/mapping.py:SHEET_MAPPINGS`.

---

## Mapping Excel → DB

Le mapping complet est défini dans **[`mapping.py`](mapping.py)**.
Pour chaque sheet :

```python
"Active": {
    "table":      "employes",
    "header_row": 2,
    "skip_rows":  [3],
    "columns":    { "ID_Employe": "matricule", ... },   # rename direct
    "derived":    { "annee_depart": ("Date_X", lambda v: v.year) },
    "extra":      { "attrition": 0 },                    # constantes
}
```

**3 mécanismes** :
- `columns` — renommage 1-to-1 Excel → DB
- `derived` — colonnes calculées (mapping enum, dates, calculs)
- `extra` — valeurs constantes injectées partout

Les colonnes Excel **non listées** sont **droppées silencieusement**.

---

## Utilisation CLI

### Test connexion

```bash
python -m etl_hr.main ping
```

### Voir l'état actuel de la DB

```bash
python -m etl_hr.main stats
```

Sortie :
```
+----------------+--------+-------------------+
| Sheet / Table  |   Lues | Insérées / Upsert |
+----------------+--------+-------------------+
| employes       |      — |              5998 |
| absences       |      — |             12450 |
| evaluations    |      — |              4200 |
| sanctions      |      — |               180 |
+----------------+--------+-------------------+
```

### Dry-run (validation sans écriture)

```bash
python -m etl_hr.main dry-run "C:/data/HR_2026-05.xlsx"
```

Lit le fichier, applique tout le mapping, affiche le récap — **mais n'écrit rien**.
Idéal pour vérifier qu'un Excel est bien formaté avant l'ingestion réelle.

### Ingestion réelle (transaction atomique)

```bash
python -m etl_hr.main load "C:/data/HR_2026-05.xlsx"
```

- Toutes les sheets sont insérées dans **une seule transaction** PostgreSQL.
- En cas d'erreur sur n'importe quelle sheet → **ROLLBACK complet**, aucune donnée écrite.
- `employes` est traité en **UPSERT** (Active + DÉPARTS combinés, doublons résolus en gardant la version DÉPARTS).
- Tables enfants : `INSERT … ON CONFLICT DO NOTHING` (idempotent).

### Mode verbose (debug)

```bash
python -m etl_hr.main -v load "C:/data/HR_2026-05.xlsx"
```

Affiche les logs DEBUG. Tous les runs sont aussi loggés dans
`etl_hr/logs/etl_YYYYMMDD_HHMMSS.log`.

---

## Workflow mensuel recommandé

```
1. RH exporte le fichier mensuel depuis HR Access  →  HR_2026-05.xlsx
2. IT lance un dry-run                              →  python -m etl_hr.main dry-run HR_2026-05.xlsx
3. Vérifier le récap (nombre de lignes par sheet)
4. Si OK, ingestion réelle                          →  python -m etl_hr.main load HR_2026-05.xlsx
5. Vérifier l'état post-ingestion                   →  python -m etl_hr.main stats
6. Le pipeline Airflow RPS prendra le relais au prochain cycle mensuel.
```

---

## Architecture

```
etl_hr/
├── __init__.py        Package marker + version
├── mapping.py         Spec Excel↔DB (sheets, colonnes, derived, extra)
├── db.py              Couche PostgreSQL (engine, transaction, INSERT/UPSERT)
├── main.py            CLI (ping, stats, dry-run, load) + orchestration
├── logs/              Logs par exécution (auto-créé)
└── README.md          Ce fichier
```

**Aucune modification** apportée à :
- Schéma DB ([`init_scripts/init_db.sql`](../init_scripts/init_db.sql))
- Pipeline Airflow ([`dags/`](../dags/))
- Preprocessing / ML ([`src/`](../src/))
- Dashboard ([`dashboard/`](../dashboard/))

L'ETL est **strictement additif** : il alimente les tables existantes.

---

## Troubleshooting

### `❌ PostgreSQL injoignable`

- Vérifier que PostgreSQL tourne : `docker compose ps`
- Vérifier les credentials dans `.env`
- Si tu lances depuis l'hôte (pas Docker), assure-toi que le port `5432` est exposé.

### `Sheet attendue absente : Active`

Le fichier Excel ne contient pas une sheet listée dans `SHEET_MAPPINGS`.
L'ETL **continue** avec les sheets présentes. Vérifie le nom exact (sensible à la casse,
y compris les accents : `DÉPARTS`, `ENTITÉ`).

### `derived 'attrition_psy' : source 'Motif_Depart' absente`

La colonne attendue n'est pas dans la sheet. Vérifie l'en-tête ligne 3.

### `UnicodeEncodeError` sur Windows

Sur certains terminaux Windows (cp1252), l'affichage d'emojis/caractères Unicode peut planter.
Solution :

```bash
set PYTHONIOENCODING=utf-8
python -m etl_hr.main load file.xlsx
```

Ou exécuter via PowerShell qui gère mieux l'UTF-8 par défaut.

### Doublons détectés (ON CONFLICT DO NOTHING)

C'est **normal** : si tu réimportes le même fichier, les lignes déjà présentes
(identifiées par leur PK) sont silencieusement ignorées. Pour forcer une réécriture
des employés (changements de poste, salaire, etc.), c'est le mode UPSERT qui s'en
charge automatiquement pour `employes`.

---

## Évolutions possibles

- [ ] Ajout d'une table `pointage_journalier` pour absorber la sheet `Pointage` telle quelle
- [ ] Mode `auto` : scan d'un dossier `data/incoming/*.xlsx` (cron-friendly)
- [ ] Table `ingestion_log` pour tracer les imports (mois, fichier, counts, user)
- [ ] Validation Pydantic des DataFrames avant INSERT
- [ ] Page Streamlit dans le dashboard pour déclencher l'import via UI

---

**Maintenu dans** : `etl_hr/`
**Compatible avec** : projet RPS BOA — schéma DB v1
