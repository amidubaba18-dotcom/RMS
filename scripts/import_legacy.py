"""Import the legacy desktop database into ``records_db_v2``.

Dry run (default) validates and prints the plan without writing::

    .venv\\Scripts\\python.exe scripts\\import_legacy.py

Apply (writes in one transaction, then verifies)::

    .venv\\Scripts\\python.exe scripts\\import_legacy.py --apply
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import get_settings
from app.db import build_engine, session_scope
from app.services.legacy_import import run_import


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write the import. Without this flag the command is a dry run.",
    )
    args = parser.parse_args()

    settings = get_settings()
    source_engine = build_engine(settings.legacy_database_url)
    try:
        with session_scope(settings.migration_database_url) as session:
            report = run_import(
                source_engine,
                session,
                apply=args.apply,
                timezone_name=settings.timezone,
            )
    finally:
        source_engine.dispose()

    print(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main()
