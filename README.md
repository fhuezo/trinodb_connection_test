# Trino DB Python Starter

Small Python starter project for querying a remote Trino server with the official `trino` Python client.

## What This Includes

- `trino_connection.py`: loads connection settings from `.env` and creates a Trino DB-API connection.
- `main.py`: runs a simple smoke-test query.
- `.env.example`: documented environment variable template.
- `requirements.txt`: Python package dependencies.

## Prerequisites

- Python 3.10 or newer
- Network access to a Trino coordinator
- A Trino user with permission to query the target catalog/schema

## Setup

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Then fill in `.env` with your Trino connection details.

## Dependencies

Install these with `python -m pip install -r requirements.txt`.

| Package | Purpose |
| --- | --- |
| `trino>=0.338.0` | Official Trino Python client used to connect and run SQL. |
| `python-dotenv>=1.0.1` | Loads local `.env` settings during development. |

The `trino` package also installs its own transitive dependencies, including `requests`, `urllib3`, `python-dateutil`, `pytz`, `tzlocal`, `lz4`, `orjson`, and `zstandard`.

## Configuration

### Option 1: Connection String

You can use a single URL-style connection string:

```dotenv
TRINO_CONNECTIONSTRING=trino://user:password@host:8080/catalog/schema
```

`trino://` defaults to plain HTTP. Use `https://` or `?http_scheme=https` for TLS.

The connection string also accepts query params:

```dotenv
TRINO_CONNECTIONSTRING=trino://user:password@host:443/catalog/schema?auth=basic&http_scheme=https&verify=true
```

Example for a local VM running Trino without authentication:

```dotenv
TRINO_CONNECTIONSTRING=trino://remote_user@192.168.4.33:8080/memory/testdb
```

If `TRINO_CONNECTIONSTRING` is set, it is used instead of the individual host, port, catalog, and schema values.

### Option 2: Individual Variables

```dotenv
TRINO_HOST=192.168.4.33
TRINO_PORT=8080
TRINO_USER=remote_user
TRINO_CATALOG=memory
TRINO_SCHEMA=testdb
TRINO_HTTP_SCHEME=http
TRINO_AUTH=none
```

For basic auth:

```dotenv
TRINO_AUTH=basic
TRINO_PASSWORD=your_password
```

For JWT auth:

```dotenv
TRINO_AUTH=jwt
TRINO_JWT=your_token
```

## Environment Variables

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `TRINO_CONNECTIONSTRING` | No | empty | URL-style connection string. Takes precedence when set. |
| `TRINO_HOST` | Yes, unless using connection string | empty | Trino coordinator host or IP. |
| `TRINO_PORT` | No | `8080` in `.env.example` | Trino coordinator port. |
| `TRINO_USER` | Yes, unless included in connection string | empty | Trino user name. |
| `TRINO_CATALOG` | No | empty | Default catalog, such as `memory`, `tpch`, or `hive`. |
| `TRINO_SCHEMA` | No | empty | Default schema inside the catalog. |
| `TRINO_HTTP_SCHEME` | No | `http` in `.env.example` | Use `http` or `https`. |
| `TRINO_AUTH` | No | `none` | Supported values: `none`, `basic`, `jwt`. |
| `TRINO_PASSWORD` | Only for basic auth | empty | Password used when `TRINO_AUTH=basic`. |
| `TRINO_JWT` | Only for JWT auth | empty | Token used when `TRINO_AUTH=jwt`. |
| `TRINO_VERIFY` | No | `true` | Whether to verify TLS certificates for HTTPS. |
| `TRINO_SOURCE` | No | `trino-db-test` | Client source label visible in Trino query metadata. |
| `TRINO_TEST_QUERY` | No | `SELECT 1` | Query executed by `main.py`. |

## Run A Smoke Test

```powershell
python main.py
```

Expected output for the default query:

```text
[1]
```

Override the smoke-test query in `.env`:

```dotenv
TRINO_TEST_QUERY=SELECT current_user
```

## Run Your Own Query

Use `connect()` from `trino_connection.py`:

```python
from trino_connection import connect

with connect() as conn:
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM memory.testdb.my_table LIMIT 10")
    rows = cursor.fetchall()

for row in rows:
    print(row)
```

## Troubleshooting

If you see an SSL error like `WRONG_VERSION_NUMBER`, your client is probably using HTTPS against an HTTP Trino endpoint. Use:

```dotenv
TRINO_HTTP_SCHEME=http
```

or:

```dotenv
TRINO_CONNECTIONSTRING=trino://user@host:8080/catalog/schema
```

If you need TLS, use:

```dotenv
TRINO_CONNECTIONSTRING=https://user@host:443/catalog/schema
```

or:

```dotenv
TRINO_CONNECTIONSTRING=trino://user@host:443/catalog/schema?http_scheme=https
```

## Security Notes

- Keep `.env` out of version control. This project ignores it in `.gitignore`.
- Commit `.env.example`, not `.env`.
- Avoid putting production passwords or JWTs in shell history.
