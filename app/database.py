# app/database.py
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from config import config

# create engine
engine = create_async_engine(config.DATABASE_URL, echo=True)

#create fabric sessions expire_on_commit=False что бы можно было работать с объектаи после комиттов
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Базовыйй класс для наших моделей
from sqlalchemy.orm import declarative_base
Base = declarative_base()