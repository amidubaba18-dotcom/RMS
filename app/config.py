"""Application configuration loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Runtime settings.

    Secrets and machine-specific paths come from ``.env`` or the process
    environment. Nothing in this module contains a credential.
    """

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Organisation Records Management System"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = False
    timezone: str = "Africa/Accra"
    log_level: str = "INFO"

    secret_key: str = Field(min_length=32)
    session_cookie_name: str = "rms_session"
    session_idle_minutes: int = 30
    session_absolute_hours: int = 12
    login_max_attempts: int = 5
    login_lockout_minutes: int = 15
    password_reset_token_minutes: int = 30
    cookie_secure: bool = True
    allowed_hosts: str = "localhost,127.0.0.1,testserver"
    force_https: bool = False

    db_host: str = "127.0.0.1"
    db_port: int = 3306
    db_name: str = "records_db_v2"
    db_user: str = "records_app"
    db_password: str

    db_migration_user: str = "records_migrator"
    db_migration_password: str

    db_backup_user: str = "records_backup"
    db_backup_password: str = ""

    legacy_db_name: str = "records_db"
    legacy_db_user: str = "records_legacy_reader"
    legacy_db_password: str = ""

    test_db_name: str = "records_test"
    web_test_db_name: str = "records_web_test"
    test_legacy_db_name: str = "records_legacy_test"
    restore_check_db_name: str = "records_restore_check"

    storage_root: Path = Path("storage")
    backup_root: Path = Path("backups")
    max_upload_mb: int = 25

    tls_cert_file: Path = Path("certs/server.crt")
    tls_key_file: Path = Path("certs/server.key")
    tls_extra_hosts: str = ""
    tls_extra_ips: str = ""

    mysql_bin_dir: Path = Path(r"C:\mysql\mysql-8.0.46-winx64\bin")

    @field_validator("timezone")
    @classmethod
    def _valid_timezone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except Exception as exc:  # pragma: no cover - defensive
            raise ValueError(f"Unknown timezone: {value}") from exc
        return value

    @property
    def allowed_host_list(self) -> list[str]:
        hosts = [part.strip() for part in self.allowed_hosts.split(",") if part.strip()]
        return hosts or ["localhost", "127.0.0.1"]

    @property
    def storage_path(self) -> Path:
        return self._resolve(self.storage_root)

    @property
    def backup_path(self) -> Path:
        return self._resolve(self.backup_root)

    @property
    def tls_cert_path(self) -> Path:
        return self._resolve(self.tls_cert_file)

    @property
    def tls_key_path(self) -> Path:
        return self._resolve(self.tls_key_file)

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @property
    def mysql_dump_path(self) -> Path:
        return self._resolve(self.mysql_bin_dir) / "mysqldump.exe"

    @property
    def mysql_client_path(self) -> Path:
        return self._resolve(self.mysql_bin_dir) / "mysql.exe"

    def _resolve(self, value: Path) -> Path:
        return value if value.is_absolute() else PROJECT_ROOT / value

    def _database_url(self, user: str, password: str, database: str) -> URL:
        return URL.create(
            "mysql+pymysql",
            username=user,
            password=password,
            host=self.db_host,
            port=self.db_port,
            database=database,
            query={"charset": "utf8mb4"},
        )

    @property
    def database_url(self) -> URL:
        return self._database_url(self.db_user, self.db_password, self.db_name)

    @property
    def migration_database_url(self) -> URL:
        return self._database_url(
            self.db_migration_user, self.db_migration_password, self.db_name
        )

    @property
    def backup_database_url(self) -> URL:
        return self._database_url(
            self.db_backup_user, self.db_backup_password, self.db_name
        )

    @property
    def legacy_database_url(self) -> URL:
        return self._database_url(
            self.legacy_db_user, self.legacy_db_password, self.legacy_db_name
        )

    @property
    def test_database_url(self) -> URL:
        return self._database_url(
            self.db_migration_user, self.db_migration_password, self.test_db_name
        )

    @property
    def web_test_database_url(self) -> URL:
        return self._database_url(
            self.db_migration_user, self.db_migration_password, self.web_test_db_name
        )

    @property
    def test_legacy_database_url(self) -> URL:
        return self._database_url(
            self.db_migration_user,
            self.db_migration_password,
            self.test_legacy_db_name,
        )

    @property
    def restore_check_database_url(self) -> URL:
        return self._database_url(
            self.db_migration_user,
            self.db_migration_password,
            self.restore_check_db_name,
        )

    def ensure_directories(self) -> None:
        for path in (
            self.storage_path,
            self.backup_path,
            self.tls_cert_path.parent,
            self.tls_key_path.parent,
        ):
            path.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


def clear_settings_cache() -> None:
    get_settings.cache_clear()
