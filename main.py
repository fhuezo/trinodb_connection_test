from __future__ import annotations

import os

from dotenv import load_dotenv

from trino_connection import connect


def main() -> None:
    load_dotenv()
    query = os.getenv("TRINO_TEST_QUERY", "SELECT 1")

    with connect() as conn:
        cursor = conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()

    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
