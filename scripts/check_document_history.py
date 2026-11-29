import asyncio

from sqlalchemy import text

from rti_mate.config import get_settings
from rti_mate.db.session import make_engine


async def main():
    engine = make_engine(get_settings())

    try:
        async with engine.connect() as conn:
            result = await conn.execute(
                text("""
                    SELECT
                        id,
                        external_id,
                        title,
                        doc_type,
                        sha256,
                        created_at,
                        updated_at
                    FROM documents
                    ORDER BY id
                """)
            )

            print("\nDOCUMENT HISTORY:")
            for row in result.mappings():
                print(dict(row))

            print("\nDATABASE MIGRATION REVISION:")
            revision = await conn.scalar(text("SELECT version_num FROM alembic_version"))
            print(revision)
            print("\nINGEST QUEUE HISTORY:")
            result = await conn.execute(
                text("""
                    SELECT
                        i.id,
                        i.job_id,
                        i.status,
                        i.attempts,
                        i.pages,
                        i.updated_at,
                        i.error,
                        i.record->>'path' AS path,
                        i.record->>'sha256' AS sha256,
                        j.created_at AS job_created_at
                    FROM ingest_items i
                    LEFT JOIN ingest_jobs j ON j.id = i.job_id
                    ORDER BY i.id
                """)
            )

            for row in result.mappings():
                print(dict(row))

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
