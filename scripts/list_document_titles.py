import asyncio

from sqlalchemy import select

from rti_mate.config import get_settings
from rti_mate.db.models import Document
from rti_mate.db.session import make_engine, make_sessionmaker


async def main():
    engine = make_engine(get_settings())
    Session = make_sessionmaker(engine)

    try:
        async with Session() as session:
            result = await session.execute(
                select(Document.id, Document.title).order_by(Document.title)
            )

            for document_id, title in result:
                print(f"{document_id} | {title}")
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
