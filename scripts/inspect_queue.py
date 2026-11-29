"""Read-only inspection of ingest queue, saved documents, and public tables."""

import asyncio

from sqlalchemy import text

from rti_mate.config import get_settings
from rti_mate.db.session import make_engine

TABLES_QUERY = """
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
  AND table_type = 'BASE TABLE'
ORDER BY table_name;
"""

QUEUE_QUERY = """
SELECT
    i.id AS item_id,
    i.status,
    i.attempts,
    i.error,
    i.record->>'title' AS queued_title,
    i.record->>'path' AS queued_path,
    i.record->>'sha256' AS queued_sha256,
    d.id AS database_id,
    d.external_id,
    d.sha256 AS saved_sha256,
    d.metadata->>'path' AS saved_path
FROM ingest_items i
LEFT JOIN documents d
    ON d.metadata->>'path' = i.record->>'path'
    OR d.sha256 = i.record->>'sha256'
ORDER BY i.id;
"""

DOCS_QUERY = """
SELECT
    id,
    external_id,
    sha256,
    metadata->>'path' AS saved_path,
    metadata->>'pages' AS saved_pages
FROM documents
ORDER BY id;
"""


async def main():
    engine = make_engine(get_settings())

    try:
        async with engine.connect() as conn:
            print("DATABASE:", await conn.scalar(text("SELECT current_database()")))
            print("SCHEMA:", await conn.scalar(text("SELECT current_schema()")))

            print("\nPUBLIC TABLES:")
            tables = await conn.execute(text(TABLES_QUERY))
            for table in tables:
                print(table[0])

            print("\nDOCUMENT COUNT:")
            print(await conn.scalar(text("SELECT COUNT(*) FROM documents")))

            print("\nQUEUE ITEMS:")
            rows = (await conn.execute(text(QUEUE_QUERY))).mappings().all()

            for row in rows:
                print("-" * 50)
                print(dict(row))

            print("\nALL SAVED DOCUMENTS:")
            docs = (await conn.execute(text(DOCS_QUERY))).mappings().all()

            for doc in docs:
                print(dict(doc))

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
