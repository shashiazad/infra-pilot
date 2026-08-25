import asyncio
from pathlib import Path

from sqlalchemy import delete, select

from app.db.models.runbook import RunbookChunk
from app.db.session import AsyncSessionLocal
from app.rag.embeddings import embed_text

RUNBOOK_DIR = Path(__file__).resolve().parents[1] / "runbooks"


async def main() -> None:
    runbooks = [
        (
            str(path.relative_to(RUNBOOK_DIR.parent)),
            path.stem,
            path.read_text(encoding="utf-8"),
        )
        for path in sorted(RUNBOOK_DIR.glob("*.md"))
    ]

    async with AsyncSessionLocal() as session:
        existing_result = await session.execute(
            select(
                RunbookChunk.source,
                RunbookChunk.title,
                RunbookChunk.content,
            )
        )
        existing = sorted(existing_result.tuples().all())
        if existing == runbooks:
            print("Runbooks are already up to date.")
            return

        await session.execute(delete(RunbookChunk))

        for source, title, content in runbooks:
            session.add(
                RunbookChunk(
                    title=title,
                    source=source,
                    content=content,
                    embedding=embed_text(content),
                )
            )
            print("Indexed:", source)

        await session.commit()


if __name__ == "__main__":
    asyncio.run(main())
