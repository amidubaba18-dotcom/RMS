"""Create a local certificate authority and a server certificate.

Install ``certs/ca.crt`` as a trusted root on the laptop and on each authorised
phone, then browse to ``https://<laptop-ip>:8443``. The CA key never leaves this
machine; keep ``certs/ca.key`` private and backed up offline.
"""

from __future__ import annotations

import argparse
import socket
import sys
from datetime import datetime, timedelta, timezone
from ipaddress import ip_address
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

from app.config import get_settings

CA_VALID_DAYS = 3650
SERVER_VALID_DAYS = 397


def _local_ipv4() -> str | None:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("10.255.255.255", 1))
        return sock.getsockname()[0]
    except OSError:
        try:
            return socket.gethostbyname(socket.gethostname())
        except OSError:
            return None
    finally:
        sock.close()


def _write_private_key(path: Path, key: rsa.RSAPrivateKey) -> None:
    path.write_bytes(
        key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        )
    )
    path.chmod(0o600)


def _write_certificate(path: Path, certificate: x509.Certificate) -> None:
    path.write_bytes(certificate.public_bytes(serialization.Encoding.PEM))
    path.chmod(0o644)


def _build_ca(organisation: str):
    key = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    name = x509.Name(
        [
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, organisation),
            x509.NameAttribute(NameOID.COMMON_NAME, f"{organisation} Local Root CA"),
        ]
    )
    now = datetime.now(timezone.utc)
    certificate = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=5))
        .not_valid_after(now + timedelta(days=CA_VALID_DAYS))
        .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
        .add_extension(
            x509.KeyUsage(
                digital_signature=False,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=True,
                crl_sign=True,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .add_extension(
            x509.SubjectKeyIdentifier.from_public_key(key.public_key()),
            critical=False,
        )
        .sign(key, hashes.SHA256())
    )
    return key, certificate


def _build_server(organisation: str, ca_key, ca_cert, dns_names, ip_values):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name(
        [
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, organisation),
            x509.NameAttribute(NameOID.COMMON_NAME, sorted(dns_names)[0]),
        ]
    )
    san_entries: list[x509.GeneralName] = [
        x509.DNSName(value) for value in sorted(dns_names)
    ]
    san_entries += [x509.IPAddress(ip_address(value)) for value in sorted(ip_values)]
    now = datetime.now(timezone.utc)
    certificate = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(ca_cert.subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=5))
        .not_valid_after(now + timedelta(days=SERVER_VALID_DAYS))
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=True,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=False,
                crl_sign=False,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .add_extension(
            x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False
        )
        .add_extension(x509.SubjectAlternativeName(san_entries), critical=False)
        .add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key()),
            critical=False,
        )
        .add_extension(
            x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False
        )
        .sign(ca_key, hashes.SHA256())
    )
    return key, certificate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Overwrite existing files.")
    parser.add_argument(
        "--dns",
        action="append",
        default=[],
        help="Additional DNS name for the certificate (repeatable).",
    )
    parser.add_argument(
        "--ip",
        action="append",
        default=[],
        help="Additional IP address for the certificate (repeatable).",
    )
    args = parser.parse_args()

    settings = get_settings()
    cert_dir = settings.tls_cert_path.parent
    cert_dir.mkdir(parents=True, exist_ok=True)
    ca_cert_path = cert_dir / "ca.crt"
    ca_key_path = cert_dir / "ca.key"

    if (settings.tls_cert_path.exists() or ca_cert_path.exists()) and not args.force:
        raise SystemExit("Certificates already exist. Pass --force to replace them.")

    organisation = settings.app_name
    ca_key, ca_cert = _build_ca(organisation)

    hostname = socket.gethostname()
    dns_names = {"localhost", hostname, *args.dns}
    dns_names |= {
        value.strip()
        for value in settings.tls_extra_hosts.split(",")
        if value.strip()
    }
    ip_addresses = {"127.0.0.1", *args.ip}
    local_ip = _local_ipv4()
    if local_ip:
        ip_addresses.add(local_ip)
    ip_addresses |= {
        value.strip()
        for value in settings.tls_extra_ips.split(",")
        if value.strip()
    }

    server_key, server_cert = _build_server(
        organisation, ca_key, ca_cert, dns_names, ip_addresses
    )

    _write_private_key(ca_key_path, ca_key)
    _write_certificate(ca_cert_path, ca_cert)
    _write_private_key(settings.tls_key_path, server_key)
    _write_certificate(settings.tls_cert_path, server_cert)

    print("Certificate files written:")
    for path in (ca_cert_path, ca_key_path, settings.tls_cert_path, settings.tls_key_path):
        print(f"  {path}")
    print("\nCertificate names:")
    print("  DNS: " + ", ".join(sorted(dns_names)))
    print("  IP:  " + ", ".join(sorted(ip_addresses)))
    print(
        "\nNext steps:\n"
        "  1. Install certs/ca.crt as a trusted root on this laptop.\n"
        "  2. Install certs/ca.crt on each authorised phone (Settings > Security >\n"
        "     Install certificate > CA certificate).\n"
        "  3. Start the server: scripts/run_server.py --port 8443\n"
        f"  4. Browse to https://{local_ip or 'localhost'}:8443\n"
        "\nNever share certs/ca.key. It can issue certificates trusted by your devices."
    )


if __name__ == "__main__":
    main()
