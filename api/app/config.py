"""Application settings shared by the API and the demo seed command."""

from pathlib import Path
from typing import Self

from psycopg import ProgrammingError
from psycopg.conninfo import conninfo_to_dict
from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_SQLITE_PREFIX = "sqlite:///"
_DEFAULT_DATABASE_URL = "postgresql://localhost:5432/startups"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[1] / ".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
        hide_input_in_errors=True,
    )

    database_url: SecretStr | None = Field(None, validation_alias="DATABASE_URL")
    database_path: str | None = Field(None, validation_alias="DATABASE_PATH")
    admin_password: SecretStr = Field(SecretStr(""), validation_alias="ADMIN_PASSWORD")
    cookie_secure: bool = Field(True, validation_alias="COOKIE_SECURE")
    allow_demo_seed: bool = Field(False, validation_alias="ALLOW_DEMO_SEED")

    @field_validator("cookie_secure", mode="before")
    @classmethod
    def parse_cookie_secure(cls, value):
        # Keep the existing opt-out: only the string "false" disables Secure.
        return value.lower() != "false" if isinstance(value, str) else value

    @field_validator("allow_demo_seed", mode="before")
    @classmethod
    def parse_allow_demo_seed(cls, value):
        return value == "true" if isinstance(value, str) else value

    @property
    def connection_url(self) -> str:
        if self.database_url and self.database_url.get_secret_value():
            return self.database_url.get_secret_value()
        if self.database_path is not None:
            return _SQLITE_PREFIX + self.database_path
        return _DEFAULT_DATABASE_URL

    @model_validator(mode="after")
    def validate_connection_url(self) -> Self:
        url = self.connection_url
        if url.startswith(_SQLITE_PREFIX):
            if not url.removeprefix(_SQLITE_PREFIX):
                raise ValueError(
                    "SQLite requires a path in DATABASE_URL or DATABASE_PATH"
                )
        else:
            try:
                conninfo_to_dict(url)
            except ProgrammingError:
                # The driver can include fragments of the DSN in its error.
                raise ValueError("DATABASE_URL is not a valid PostgreSQL DSN") from None
        return self


class MigrationSettings(BaseSettings):
    model_config = SettingsConfigDict(case_sensitive=True, hide_input_in_errors=True)

    database_url: SecretStr = Field(validation_alias="MIGRATION_DATABASE_URL")
