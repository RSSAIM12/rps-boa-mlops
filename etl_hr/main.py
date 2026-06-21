"""
ETL HR — CLI d'ingestion mensuelle d'un fichier Excel BOA vers PostgreSQL.

Sous-commandes :
  load <file>      Ingère un fichier Excel dans la DB (transaction atomique).
  dry-run <file>   Lit + valide + affiche le récap, SANS écrire en DB.
  stats            Affiche le nombre de lignes par table cible.
  ping             Teste la connexion PostgreSQL.

Exemples :
  python -m etl_hr.main ping
  python -m etl_hr.main dry-run "C:/data/HR_2026-05.xlsx"
  python -m etl_hr.main load    "C:/data/HR_2026-05.xlsx"
  python -m etl_hr.main stats
"""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from etl_hr import db
from etl_hr.mapping import IGNORED_SHEETS, SHEET_MAPPINGS, get_target_tables

try:
    from tabulate import tabulate

    HAS_TABULATE = True
except ImportError:
    HAS_TABULATE = False


# ─── Logging ────────────────────────────────────────────────────────────────
LOGS_DIR = Path(__file__).resolve().parent / "logs"
LOGS_DIR.mkdir(exist_ok=True)


def _setup_logging(verbose: bool = False) -> None:
    """Console + fichier (rotation par exécution)."""
    level = logging.DEBUG if verbose else logging.INFO
    log_file = LOGS_DIR / f"etl_{datetime.now():%Y%m%d_%H%M%S}.log"
    fmt = "%(asctime)s [%(levelname)-7s] %(name)s: %(message)s"
    logging.basicConfig(
        level=level,
        format=fmt,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(log_file, encoding="utf-8"),
        ],
    )
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)


log = logging.getLogger("etl_hr")


# ─── Lecture & transformation d'une sheet ───────────────────────────────────
def _read_sheet(xl: pd.ExcelFile, sheet_name: str, spec: dict) -> pd.DataFrame:
    """
    Lit une sheet Excel en respectant son header_row + skip_rows.
    Retourne DataFrame brut (colonnes Excel originales).
    """
    df = xl.parse(
        sheet_name=sheet_name,
        header=spec["header_row"],
        skiprows=spec.get("skip_rows", []) or None,
    )
    # Lignes 100% vides → drop
    df = df.dropna(how="all")
    log.debug("  Sheet `%s` : %d lignes brutes lues", sheet_name, len(df))
    return df


def _apply_mapping(df: pd.DataFrame, spec: dict) -> pd.DataFrame:
    """
    Pipeline de transformation pour une sheet :
      1. Apply derived (colonnes calculées depuis Excel)
      2. Rename colonnes Excel → DB
      3. Drop colonnes non mappées
      4. Inject extra (constantes)
    """
    rename_map: dict[str, str] = spec.get("columns", {})
    derived: dict[str, tuple] = spec.get("derived", {})
    extra: dict[str, Any] = spec.get("extra", {})

    # 1. Derived : calculs avant rename (utilisent les noms Excel)
    derived_cols: dict[str, list] = {}
    for db_col, (source, fn) in derived.items():
        if source is None:
            derived_cols[db_col] = df.apply(lambda row: fn(row.to_dict()), axis=1).tolist()
        elif source in df.columns:
            derived_cols[db_col] = df[source].apply(lambda v: None if pd.isna(v) else fn(v)).tolist()
        else:
            log.warning("    derived `%s` : source `%s` absente, NULL injecté", db_col, source)
            derived_cols[db_col] = [None] * len(df)

    # 2. Rename (no-op si rename_map vide)
    if rename_map:
        df = df.rename(columns=rename_map)

    # 3. Drop colonnes non mappées — sauf en mode passthrough (aucun mapping défini)
    if rename_map or derived or extra:
        keep = set(rename_map.values()) | set(derived.keys()) | set(extra.keys())
        df = df[[c for c in df.columns if c in keep]]
    # else: passthrough — on garde toutes les colonnes Excel telles quelles

    # 4. Inject derived
    for db_col, values in derived_cols.items():
        df[db_col] = values

    # 5. Inject extra (constantes scalaires)
    for k, v in extra.items():
        df[k] = v

    # Nettoyage : matricule obligatoire
    if "matricule" in df.columns:
        df = df[df["matricule"].notna()].copy()
        df["matricule"] = df["matricule"].astype(str).str.strip()
        df = df[df["matricule"] != ""].copy()

    return df.reset_index(drop=True)


def process_file(file_or_path) -> dict[str, dict]:
    """
    Lit toutes les sheets utiles, applique mapping, retourne :
      { sheet_name : { 'spec': dict, 'df': DataFrame, 'rows': int } }

    `file_or_path` peut être un Path/str OU un file-like (BytesIO Streamlit).
    """
    log.info("Lecture du fichier : %s", getattr(file_or_path, "name", file_or_path))
    xl = pd.ExcelFile(file_or_path)
    available = set(xl.sheet_names)
    log.info("  Sheets présentes : %s", ", ".join(sorted(available)))

    # Sheets ignorées (info uniquement)
    for s, reason in IGNORED_SHEETS.items():
        if s in available:
            log.info("  ⏭️  Sheet ignorée `%s` — %s", s, reason)

    result: dict[str, dict] = {}
    for sheet_name, spec in SHEET_MAPPINGS.items():
        if sheet_name not in available:
            log.warning("  ⚠️  Sheet attendue absente : `%s` (skip)", sheet_name)
            continue
        try:
            raw = _read_sheet(xl, sheet_name, spec)
            cleaned = _apply_mapping(raw, spec)
            result[sheet_name] = {"spec": spec, "df": cleaned, "rows": len(cleaned)}
            log.info("  ✅ `%-12s` → table `%-12s` : %d ligne(s) prêtes", sheet_name, spec["table"], len(cleaned))
        except Exception as e:
            log.exception("  ❌ Échec traitement sheet `%s` : %s", sheet_name, e)
            raise
    return result


# ─── Insertion atomique ──────────────────────────────────────────────────────
def insert_all(processed: dict[str, dict]) -> dict[str, int]:
    """
    Insère toutes les sheets dans une transaction unique.
    Ordre FK : employes (UPSERT) → autres tables (INSERT DO NOTHING).
    """
    counts: dict[str, int] = {}
    # Combine Active + DÉPARTS en un seul DataFrame pour `employes` (UPSERT unique)
    employes_dfs = [p["df"] for s, p in processed.items() if p["spec"]["table"] == "employes"]

    with db.transaction() as conn:
        if employes_dfs:
            combined = pd.concat(employes_dfs, ignore_index=True, sort=False)
            # Si même matricule présent dans Active ET DÉPARTS → garder DÉPARTS (dernière ligne)
            combined = combined.drop_duplicates(subset=["matricule"], keep="last")
            n = db.upsert_dataframe(conn, "employes", combined, conflict_keys=["matricule"])
            counts["employes"] = n

        # Autres tables (enfants) — INSERT DO NOTHING
        for sheet_name, p in processed.items():
            tbl = p["spec"]["table"]
            if tbl == "employes":
                continue
            n = db.insert_dataframe(conn, tbl, p["df"])
            counts[tbl] = counts.get(tbl, 0) + n

    return counts


# ─── Affichage récap ─────────────────────────────────────────────────────────
def _print_summary(title: str, rows: list[list]) -> None:
    headers = ["Sheet / Table", "Lues", "Insérées / Upsert"]
    print()
    print("─" * 60)
    print(f"  {title}")
    print("─" * 60)
    if HAS_TABULATE:
        print(tabulate(rows, headers=headers, tablefmt="github", numalign="right"))
    else:
        print(f"{'Sheet/Table':<25}{'Lues':>10}{'Insérées':>15}")
        for r in rows:
            print(f"{str(r[0]):<25}{str(r[1]):>10}{str(r[2]):>15}")
    print()


# ─── Sous-commandes CLI ──────────────────────────────────────────────────────
def cmd_ping(_args: argparse.Namespace) -> int:
    if db.ping():
        log.info("✅ PostgreSQL OK")
        return 0
    log.error("❌ PostgreSQL injoignable")
    return 1


def cmd_stats(_args: argparse.Namespace) -> int:
    rows = [[t, "—", db.table_count(t)] for t in get_target_tables()]
    _print_summary("Statistiques tables cibles", rows)
    return 0


def cmd_dry_run(args: argparse.Namespace) -> int:
    file_path = Path(args.file).resolve()
    if not file_path.exists():
        log.error("Fichier introuvable : %s", file_path)
        return 1
    processed = process_file(file_path)
    rows = [[s, len(p["df"]), "— (dry-run)"] for s, p in processed.items()]
    _print_summary("DRY RUN — aucune écriture DB", rows)
    return 0


def cmd_load(args: argparse.Namespace) -> int:
    file_path = Path(args.file).resolve()
    if not file_path.exists():
        log.error("Fichier introuvable : %s", file_path)
        return 1
    if not db.ping():
        log.error("PostgreSQL injoignable — abort")
        return 1

    processed = process_file(file_path)
    if not processed:
        log.warning("Aucune sheet à insérer.")
        return 0

    log.info("Démarrage de la transaction atomique…")
    try:
        counts = insert_all(processed)
    except Exception as e:
        log.error("❌ Import ROLLBACK : %s", e)
        return 1

    # Récap : 1 ligne par sheet + total par table
    rows = []
    for sheet_name, p in processed.items():
        tbl = p["spec"]["table"]
        rows.append([f"{sheet_name} → {tbl}", len(p["df"]), counts.get(tbl, 0)])
    _print_summary("✅ Import terminé (COMMIT)", rows)
    return 0


# ─── Entry point ─────────────────────────────────────────────────────────────
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="etl_hr",
        description="ETL HR -- ingestion Excel BOA vers PostgreSQL",
    )
    p.add_argument("-v", "--verbose", action="store_true", help="logs DEBUG")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("ping", help="Test connexion PostgreSQL").set_defaults(func=cmd_ping)
    sub.add_parser("stats", help="Compte les lignes par table cible").set_defaults(func=cmd_stats)

    p_dry = sub.add_parser("dry-run", help="Lit + valide sans écrire")
    p_dry.add_argument("file", help="Chemin du fichier Excel")
    p_dry.set_defaults(func=cmd_dry_run)

    p_load = sub.add_parser("load", help="Ingère le fichier Excel en DB")
    p_load.add_argument("file", help="Chemin du fichier Excel")
    p_load.set_defaults(func=cmd_load)

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    _setup_logging(args.verbose)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
