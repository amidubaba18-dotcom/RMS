"""Run the local HTTPS server for the laptop and authorised LAN devices."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import uvicorn

from app.config import get_settings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="0.0.0.0", help="Bind address.")
    parser.add_argument("--port", type=int, default=8443, help="Bind port.")
    parser.add_argument("--reload", action="store_true", help="Development reload.")
    parser.add_argument(
        "--no-tls",
        action="store_true",
        help="Serve plain HTTP (development only; never expose to the LAN).",
    )
    args = parser.parse_args()

    settings = get_settings()
    use_tls = not args.no_tls
    cert = settings.tls_cert_path
    key = settings.tls_key_path

    if use_tls and not (cert.exists() and key.exists()):
        raise SystemExit(
            "TLS certificate not found. Run scripts/generate_certificate.py first, "
            "or pass --no-tls for local development."
        )

    uvicorn.run(
        "app.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        ssl_certfile=str(cert) if use_tls else None,
        ssl_keyfile=str(key) if use_tls else None,
        proxy_headers=True,
        forwarded_allow_ips="127.0.0.1",
    )


if __name__ == "__main__":
    main()
