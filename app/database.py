from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.config import config
import os

# Создаём папку для данных
os.makedirs("data", exist_ok=True)

engine = create_async_engine(config.DATABASE_URL, echo=False)  # echo=False для продакшена
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Таблицы созданы успешно!")

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session