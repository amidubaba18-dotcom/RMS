"""Create a verified logical backup of ``records_db_v2``.

The dump is written with ``mysqldump --single-transaction`` using the dedicated
backup account. Unless ``--no-verify`` is given, the dump is restored into the
scratch ``records_restore_check`` database and row counts are compared.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text

from app.config import get_settings
from app.db import build_engine, session_scope
from app.models.operations import BackupJob
from app.utils.dates import utcnow


def _table_counts(engine, database: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    with engine.connect() as connection:
        tables = connection.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = :schema AND table_type = 'BASE TABLE' "
                "ORDER BY table_name"
            ),
            {"schema": database},
        ).scalars()
        for table in tables:
            counts[table] = int(
                connection.execute(
                    text(f"SELECT COUNT(*) FROM `{database}`.`{table}`")
                ).scalar_one()
            )
    return counts


def _clear_scratch_database(engine) -> None:
    with engine.begin() as connection:
        connection.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        tables = connection.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = DATABASE()"
            )
        ).scalars()
        for table in tables:
            connection.execute(text(f"DROP TABLE IF EXISTS `{table}`"))
        connection.execute(text("SET FOREIGN_KEY_CHECKS=1"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--label", default="manual", help="Label stored in the manifest.")
    parser.add_argument(
        "--no-verify",
        action="store_true",
        help="Skip the restore verification (not recommended).",
    )
    args = parser.parse_args()

    settings = get_settings()
    if not settings.mysql_dump_path.exists():
        raise SystemExit(f"mysqldump not found at {settings.mysql_dump_path}")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = settings.backup_path
    backup_dir.mkdir(parents=True, exist_ok=True)
    dump_path = backup_dir / f"records_db_v2_{args.label}_{timestamp}.sql"
    manifest_path = backup_dir / f"records_db_v2_{args.label}_{timestamp}.json"

    backup_password = settings.backup_database_url.password or ""
    env = os.environ.copy()
    env["MYSQL_PWD"] = backup_password

    command = [
        str(settings.mysql_dump_path),
        f"--host={settings.db_host}",
        f"--port={settings.db_port}",
        f"--user={settings.db_backup_user}",
        "--single-transaction",
        "--quick",
        "--triggers",
        "--default-character-set=utf8mb4",
        "--no-tablespaces",
        "--set-gtid-purged=OFF",
        settings.db_name,
    ]
    with dump_path.open("wb") as handle:
        result = subprocess.run(
            command, stdout=handle, stderr=subprocess.PIPE, env=env, check=False
        )
    if result.returncode != 0:
        dump_path.unlink(missing_ok=True)
        raise SystemExit(
            "mysqldump failed: " + result.stderr.decode("utf-8", "replace").strip()
        )
    if dump_path.stat().st_size < 1024:
        raise SystemExit("Dump is unexpectedly small; refusing to keep it.")

    digest = hashlib.sha256(dump_path.read_bytes()).hexdigest()
    manifest: dict[str, object] = {
        "label": args.label,
        "created_at": utcnow().isoformat() + "Z",
        "application_version": settings.app_version,
        "database": settings.db_name,
        "file": str(dump_path),
        "bytes": dump_path.stat().st_size,
        "sha256": digest,
        "verified": False,
    }

    source_engine = build_engine(settings.backup_database_url)
    scratch_engine = build_engine(settings.restore_check_database_url)
    try:
        source_counts = _table_counts(source_engine, settings.db_name)
        manifest["table_counts"] = source_counts
        with source_engine.connect() as connection:
            manifest["alembic_revision"] = connection.execute(
                text(f"SELECT version_num FROM `{settings.db_name}`.alembic_version")
            ).scalar_one()

        if not args.no_verify:
            if not settings.mysql_client_path.exists():
                raise SystemExit(
                    f"mysql client not found at {settings.mysql_client_path}"
                )
            _clear_scratch_database(scratch_engine)
            restore_env = os.environ.copy()
            restore_env["MYSQL_PWD"] = settings.db_migration_password or ""
            with dump_path.open("rb") as handle:
                result = subprocess.run(
                    [
                        str(settings.mysql_client_path),
                        f"--host={settings.db_host}",
                        f"--port={settings.db_port}",
                        f"--user={settings.db_migration_user}",
                        settings.restore_check_db_name,
                    ],
                    stdin=handle,
                    stderr=subprocess.PIPE,
                    env=restore_env,
                    check=False,
                )
            if result.returncode != 0:
                raise SystemExit(
                    "Restore verification failed: "
                    + result.stderr.decode("utf-8", "replace").strip()
                )
            restored_counts = _table_counts(
                scratch_engine, settings.restore_check_db_name
            )
            if restored_counts != source_counts:
                raise SystemExit(
                    "Restore verification mismatch: "
                    f"source={source_counts} restored={restored_counts}"
                )
            _clear_scratch_database(scratch_engine)
            manifest["verified"] = True
    finally:
        source_engine.dispose()
        scratch_engine.dispose()

    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    try:
        with session_scope(settings.database_url) as session:
            session.add(
                BackupJob(
                    filename=dump_path.name,
                    kind="database",
                    status="completed",
                    finished_at=utcnow(),
                    size_bytes=dump_path.stat().st_size,
                    sha256=digest,
                    storage_path=str(dump_path),
                    notes=json.dumps({"label": args.label, "verified": manifest["verified"]}),
                )
            )
    except Exception as exc:  # pragma: no cover - database may be unavailable
        print(f"Warning: could not record backup job: {exc}")

    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
