"""Create database tables. Use sync engine for init (e.g. PostgreSQL)."""
import asyncio
from sqlalchemy import text
from app.database import engine, Base
from app.models import User, Document, ExtractedClause, FinancialMetric, AuditLog, Embedding


async def init():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Tables created.")


if __name__ == "__main__":
    asyncio.run(init())
