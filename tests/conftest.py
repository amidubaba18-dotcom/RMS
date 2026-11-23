"""Shared pytest fixtures.

Tests run against ``records_test`` and ``records_legacy_test`` (created by
``scripts/provision_database.py``). Each test executes inside a transaction that
is rolled back afterwards, so tests never touch ``records_db_v2`` or the live
legacy database.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app import models  # noqa: F401  (populates Base.metadata)
from app.config import PROJECT_ROOT, get_settings
from app.db import Base
from app.main import create_app

LEGACY_TABLES = (
    "document_movements",
    "documents",
    "users",
    "document_types",
    "classifications",
    "departments",
    "roles",
)


def _alembic_config(url: str) -> Config:
    config = Config(str(PROJECT_ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(PROJECT_ROOT / "alembic"))
    os.environ["ALEMBIC_DATABASE_URL"] = url
    return config


@pytest.fixture(scope="session")
def settings():
    if not (PROJECT_ROOT / ".env").exists():
        pytest.exit(
            "No .env file found. Run scripts/provision_database.py first.",
            returncode=2,
        )
    return get_settings()


@pytest.fixture(scope="session")
def test_engine(settings):
    url = settings.test_database_url.render_as_string(hide_password=False)
    engine = create_engine(url, pool_pre_ping=True, future=True)
    with engine.begin() as connection:
        connection.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(text(f"DROP TABLE IF EXISTS `{table.name}`"))
        connection.execute(text("DROP TABLE IF EXISTS alembic_version"))
        connection.execute(text("SET FOREIGN_KEY_CHECKS=1"))
    command.upgrade(_alembic_config(url), "head")
    yield engine
    engine.dispose()


@pytest.fixture()
def db(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, expire_on_commit=False, autoflush=False)
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()


@pytest.fixture()
def seeded(db):
    from app.services.seed import seed_reference_data

    seed_reference_data(db)
    db.flush()
    return db


@pytest.fixture()
def legacy_engine(settings):
    url = settings.test_legacy_database_url.render_as_string(hide_password=False)
    engine = create_engine(url, pool_pre_ping=True, future=True)
    from tests.legacy_fixture import create_legacy_schema, drop_legacy_schema

    drop_legacy_schema(engine)
    create_legacy_schema(engine)
    yield engine
    drop_legacy_schema(engine)
    engine.dispose()


@pytest.fixture()
def web_engine(settings):
    """Dedicated database for end-to-end web tests (never records_db_v2)."""
    url = settings.web_test_database_url.render_as_string(hide_password=False)
    engine = create_engine(url, pool_pre_ping=True, future=True)
    with engine.begin() as connection:
        connection.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(text(f"DROP TABLE IF EXISTS `{table.name}`"))
        connection.execute(text("DROP TABLE IF EXISTS alembic_version"))
        connection.execute(text("SET FOREIGN_KEY_CHECKS=1"))
    command.upgrade(_alembic_config(url), "head")
    yield engine
    engine.dispose()


@pytest.fixture()
def web_client(settings, web_engine):
    web_settings = settings.model_copy(
        update={
            "db_name": settings.web_test_db_name,
            "db_user": settings.db_migration_user,
            "db_password": settings.db_migration_password,
            "environment": "test",
            "cookie_secure": False,
        }
    )
    application = create_app(web_settings)
    with TestClient(application) as client:
        yield client, web_engine, web_settings
