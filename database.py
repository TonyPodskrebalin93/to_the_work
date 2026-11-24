from sqlalchemy.ext.asyncio import (
    create_async_engine, async_sessionmaker, AsyncSession,
)

from collections.abc import AsyncGenerator
# from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base

# SYNC_DATABASE_URL = "postgresql+psycopg://Anton@localhost:5432/fastapi_bank"
# sync_engine = create_engine(SYNC_DATABASE_URL)
# SyncSessionLocal = sessionmaker(
#     bind=sync_engine,
#     autoflush=False,
# )
# Синхронное подключение - пока для старых CRUD - функций


ASYNC_DATABASE_URL = "postgresql+asyncpg://Anton@localhost:5432/fastapi_bank"

async_engine = create_async_engine(ASYNC_DATABASE_URL)

AsyncSessionLocal = async_sessionmaker(
    autoflush=False,
    bind=async_engine,
)
# Асинхронное подлючение - для нового кода
Base = declarative_base()

#
# def sync_get_db() -> Generator[Session, None, None]:
#     db = SyncSessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()


async def async_get_db() -> AsyncGenerator[AsyncSession, None]:
    db = AsyncSessionLocal()
    try:
        yield db
    finally:
        await db.close()
