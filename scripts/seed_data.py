"""Insert or repair reference data without overwriting administrator changes."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import get_settings
from app.db import session_scope
from app.services.seed import seed_reference_data


def main() -> None:
    settings = get_settings()
    with session_scope(settings.migration_database_url) as session:
        counts = seed_reference_data(session)
    print(json.dumps({"inserted": counts}, indent=2))


if __name__ == "__main__":
    main()
