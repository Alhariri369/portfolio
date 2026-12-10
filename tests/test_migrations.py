"""Verify Alembic migrations upgrade, check, downgrade, and re-upgrade cleanly."""
from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

from app.core.db import Base
import app.models  # noqa: F401 - ensure all models are registered on Base.metadata

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


def _make_config(db_url: str) -> Config:
    cfg = Config(str(ALEMBIC_INI))
    cfg.set_main_option("sqlalchemy.url", db_url)
    return cfg


def test_alembic_upgrade_check_and_downgrade(tmp_path: Path) -> None:
    db_path = tmp_path / "alembic_test.db"
    db_url = "sqlite:///" + str(db_path).replace("\\", "/")
    cfg = _make_config(db_url)

    # 1. Upgrade fresh DB to head and confirm all ORM tables exist.
    command.upgrade(cfg, "head")
    eng = create_engine(db_url)
    try:
        tables = set(inspect(eng).get_table_names())
        expected = set(Base.metadata.tables.keys())
        assert expected.issubset(tables)
        assert "alembic_version" in tables
    finally:
        eng.dispose()

    # 2. Confirm zero schema drift between Base.metadata and the migrated DB.
    command.check(cfg)

    # 3. Downgrade to base and confirm all application tables are dropped.
    command.downgrade(cfg, "base")
    eng = create_engine(db_url)
    try:
        tables_after_down = set(inspect(eng).get_table_names())
        assert tables_after_down - {"alembic_version"} == set()
    finally:
        eng.dispose()

    # 4. Re-upgrade to head cleanly.
    command.upgrade(cfg, "head")
    eng = create_engine(db_url)
    try:
        tables_after_reup = set(inspect(eng).get_table_names())
        assert set(Base.metadata.tables.keys()).issubset(tables_after_reup)
    finally:
        eng.dispose()
