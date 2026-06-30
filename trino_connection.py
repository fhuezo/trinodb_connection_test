from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

import trino
from dotenv import load_dotenv
from trino.auth import BasicAuthentication, JWTAuthentication


@dataclass(frozen=True)
class TrinoConfig:
    host: str
    port: int
    user: str
    catalog: str | None
    schema: str | None
    http_scheme: str
    auth: str
    password: str | None
    jwt: str | None
    verify: bool
    source: str


def _required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def _optional(name: str) -> str | None:
    value = os.getenv(name)
    return value if value else None


def _bool(name: str, default: bool = True) -> bool:
    value = os.getenv(name)
    return _parse_bool(value, default)


def _parse_bool(value: str | None, default: bool = True) -> bool:
    if value is None or value == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def _first(query: dict[str, list[str]], name: str) -> str | None:
    values = query.get(name)
    if not values:
        return None
    return values[0] or None


def _config_from_connection_string(connection_string: str) -> TrinoConfig:
    parsed = urlparse(connection_string)
    query = parse_qs(parsed.query)

    if parsed.scheme not in {"trino", "http", "https"}:
        raise ValueError("TRINO_CONNECTIONSTRING must start with trino://, http://, or https://")

    if not parsed.hostname:
        raise ValueError("TRINO_CONNECTIONSTRING must include a host")

    path_parts = [unquote(part) for part in parsed.path.split("/") if part]
    catalog = path_parts[0] if len(path_parts) >= 1 else _optional("TRINO_CATALOG")
    schema = path_parts[1] if len(path_parts) >= 2 else _optional("TRINO_SCHEMA")
    password = unquote(parsed.password) if parsed.password else _optional("TRINO_PASSWORD")
    auth = _first(query, "auth") or os.getenv("TRINO_AUTH")

    if not auth:
        auth = "basic" if password else "none"

    http_scheme = _first(query, "http_scheme")
    if not http_scheme:
        http_scheme = parsed.scheme if parsed.scheme in {"http", "https"} else "http"

    return TrinoConfig(
        host=parsed.hostname,
        port=parsed.port or int(_first(query, "port") or os.getenv("TRINO_PORT", "443")),
        user=unquote(parsed.username) if parsed.username else _required("TRINO_USER"),
        catalog=catalog,
        schema=schema,
        http_scheme=http_scheme,
        auth=auth.strip().lower(),
        password=password,
        jwt=_first(query, "jwt") or _optional("TRINO_JWT"),
        verify=_parse_bool(_first(query, "verify") or os.getenv("TRINO_VERIFY"), True),
        source=_first(query, "source") or os.getenv("TRINO_SOURCE", "trino-db-test"),
    )


def load_config() -> TrinoConfig:
    load_dotenv()

    connection_string = os.getenv("TRINO_CONNECTIONSTRING")
    if connection_string:
        return _config_from_connection_string(connection_string)

    return TrinoConfig(
        host=_required("TRINO_HOST"),
        port=int(os.getenv("TRINO_PORT", "443")),
        user=_required("TRINO_USER"),
        catalog=_optional("TRINO_CATALOG"),
        schema=_optional("TRINO_SCHEMA"),
        http_scheme=os.getenv("TRINO_HTTP_SCHEME", "https"),
        auth=os.getenv("TRINO_AUTH", "none").strip().lower(),
        password=_optional("TRINO_PASSWORD"),
        jwt=_optional("TRINO_JWT"),
        verify=_bool("TRINO_VERIFY", True),
        source=os.getenv("TRINO_SOURCE", "trino-db-test"),
    )


def _auth(config: TrinoConfig) -> Any | None:
    if config.auth in {"", "none"}:
        return None

    if config.auth == "basic":
        if not config.password:
            raise ValueError("TRINO_PASSWORD is required when TRINO_AUTH=basic")
        return BasicAuthentication(config.user, config.password)

    if config.auth == "jwt":
        if not config.jwt:
            raise ValueError("TRINO_JWT is required when TRINO_AUTH=jwt")
        return JWTAuthentication(config.jwt)

    raise ValueError("TRINO_AUTH must be one of: none, basic, jwt")


def connect(config: TrinoConfig | None = None) -> trino.dbapi.Connection:
    config = config or load_config()

    return trino.dbapi.connect(
        host=config.host,
        port=config.port,
        user=config.user,
        catalog=config.catalog,
        schema=config.schema,
        http_scheme=config.http_scheme,
        auth=_auth(config),
        verify=config.verify,
        source=config.source,
    )
