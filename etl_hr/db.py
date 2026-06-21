"""
Couche d'accès PostgreSQL — engine SQLAlchemy + helpers transaction.

Charge la config depuis .env (POSTGRES_HOST/PORT/USER/PASSWORD/DB).
Fournit :
  - get_engine()                   : engine SQLAlchemy (cached)
  - transaction()                  : context manager BEGIN…COMMIT/ROLLBACK
  - insert_dataframe(...)          : INSERT bulk avec ON CONFLICT DO NOTHING
  - upsert_dataframe(...)          : UPSERT sur clé donnée (pour employes)
  - table_count(...)               : SELECT COUNT(*) — pour récap
"""

from __future__ import annotations

import logging
import os
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
from typing import Iterator

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

log = logging.getLogger(__name__)


# ─── Configuration ──────────────────────────────────────────────────────────
def _load_env() -> None:
    """Charge .env depuis la racine du projet (parent du dossier etl_hr)."""
    project_root = Path(__file__).resolve().parent.parent
    env_path = project_root / ".env"
    if env_path.exists():
        load_dotenv(env_path)
    else:
        log.warning(".env introuvable à %s — utilisation des variables d'env système", env_path)


def _build_pg_uri() -> str:
    """Construit l'URI PostgreSQL depuis les variables d'env.

    - Dans un conteneur Docker : utilise POSTGRES_HOST (nom de service, ex: 'postgres')
    - En CLI sur l'hôte         : utilise POSTGRES_HOST_LOCAL si défini, sinon 'localhost'
    """
    _load_env()
    user = os.getenv("POSTGRES_USER", "rps_user")
    pwd = os.getenv("POSTGRES_PASSWORD", "rps_secure_2024")
    db = os.getenv("POSTGRES_DB", "rps_db")
    in_docker = os.path.exists("/.dockerenv")
    if in_docker:
        host = os.getenv("POSTGRES_HOST", "postgres")
    else:
        host = os.getenv("POSTGRES_HOST_LOCAL") or "localhost"
    port = os.getenv("POSTGRES_PORT", "5432")
    return f"postgresql+psycopg2://{user}:{pwd}@{host}:{port}/{db}"


# ─── Engine (lazy, cached) ──────────────────────────────────────────────────
@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Retourne un Engine SQLAlchemy partagé (instancié une seule fois)."""
    uri = _build_pg_uri()
    safe = uri.replace(os.getenv("POSTGRES_PASSWORD", ""), "***")
    log.info("Connexion PostgreSQL : %s", safe)
    return create_engine(uri, pool_pre_ping=True, future=False)


def ping() -> bool:
    """Test de connexion. Retourne True si OK."""
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except SQLAlchemyError as e:
        log.error("Connexion PostgreSQL échouée : %s", e)
        return False


# ─── Transaction (context manager atomique) ─────────────────────────────────
@contextmanager
def transaction() -> Iterator:
    """
    Context manager pour une transaction atomique multi-tables.

    Utilisation :
        with transaction() as conn:
            insert_dataframe(conn, "employes", df1)
            insert_dataframe(conn, "absences", df2)
        # COMMIT automatique en sortie sans exception, sinon ROLLBACK.
    """
    conn = get_engine().connect()
    trans = conn.begin()
    try:
        yield conn
        trans.commit()
        log.debug("Transaction COMMIT OK")
    except Exception as e:
        trans.rollback()
        log.error("Transaction ROLLBACK : %s", e)
        raise
    finally:
        conn.close()


# ─── Conversion DataFrame → records (NaT/NaN/NA → None) ────────────────────
def _df_to_records(df: pd.DataFrame) -> list[dict]:
    """Convertit un DataFrame en liste de dicts en remplaçant NaT/NaN/NA par None.

    pandas.notnull ne couvre pas tous les cas pour to_dict() — on itère pour être
    100% sûr que SQL recevra des None Python (= NULL) et non des NaT/NaN string.
    """
    records = df.to_dict(orient="records")
    for r in records:
        for k, v in list(r.items()):
            # pd.isna gère NaT, NaN, NA, None — mais lève sur arrays
            try:
                if pd.isna(v):
                    r[k] = None
            except (TypeError, ValueError):
                pass
    return records


# ─── Helpers INSERT ─────────────────────────────────────────────────────────
def insert_dataframe(
    conn,
    table: str,
    df: pd.DataFrame,
    chunk_size: int = 1000,
) -> int:
    """
    INSERT bulk d'un DataFrame avec ON CONFLICT DO NOTHING.

    - Convertit les NaN pandas en NULL SQL.
    - Insère par chunks pour limiter la mémoire.
    - Retourne le nombre total de lignes insérées.

    À utiliser dans un with transaction() as conn:
    """
    if df.empty:
        return 0

    cols = list(df.columns)
    placeholders = ", ".join([f":{c}" for c in cols])
    col_list = ", ".join(cols)
    sql = text(f"INSERT INTO {table} ({col_list}) VALUES ({placeholders}) " f"ON CONFLICT DO NOTHING")

    records = _df_to_records(df)
    inserted = 0
    for i in range(0, len(records), chunk_size):
        batch = records[i : i + chunk_size]
        result = conn.execute(sql, batch)
        inserted += result.rowcount or 0
    log.info("  %-20s : %d ligne(s) insérée(s) (sur %d lues)", table, inserted, len(df))
    return inserted


def upsert_dataframe(
    conn,
    table: str,
    df: pd.DataFrame,
    conflict_keys: list[str],
    update_cols: list[str] | None = None,
    chunk_size: int = 1000,
) -> int:
    """
    UPSERT (INSERT ... ON CONFLICT (keys) DO UPDATE SET ...).

    Utilisé pour employes où DÉPARTS doit mettre à jour les colonnes de départ
    sur les lignes Active déjà insérées.

    - conflict_keys : colonnes de la contrainte unique (ex: ['matricule'])
    - update_cols   : colonnes à mettre à jour. None = toutes sauf conflict_keys.
    """
    if df.empty:
        return 0

    cols = list(df.columns)
    if update_cols is None:
        update_cols = [c for c in cols if c not in conflict_keys]

    placeholders = ", ".join([f":{c}" for c in cols])
    col_list = ", ".join(cols)
    conflict_list = ", ".join(conflict_keys)
    update_clause = ", ".join([f"{c} = EXCLUDED.{c}" for c in update_cols])
    sql = text(
        f"INSERT INTO {table} ({col_list}) VALUES ({placeholders}) "
        f"ON CONFLICT ({conflict_list}) DO UPDATE SET {update_clause}"
    )

    records = _df_to_records(df)
    affected = 0
    for i in range(0, len(records), chunk_size):
        batch = records[i : i + chunk_size]
        result = conn.execute(sql, batch)
        affected += result.rowcount or 0
    log.info("  %-20s : %d ligne(s) upsert (sur %d lues)", table, affected, len(df))
    return affected


# ─── Utilitaires ────────────────────────────────────────────────────────────
def table_count(table: str) -> int:
    """SELECT COUNT(*) FROM <table>. Retourne 0 si la table n'existe pas."""
    try:
        with get_engine().connect() as conn:
            row = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
        return int(row or 0)
    except SQLAlchemyError:
        return 0
