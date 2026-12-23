# app/lifespan.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import inspect, text
from database import engine, Base

@asynccontextmanager
async def lifespan(app: FastAPI):

    print("Starting up...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        # Добавляем владельца только в старую таблицу из первой части.
        columns = await conn.run_sync(lambda connection: inspect(connection).get_columns("advertisements"))
        if not any(column["name"] == "user_id" for column in columns):
            await conn.execute(text("""
                ALTER TABLE advertisements
                ADD COLUMN IF NOT EXISTS user_id integer REFERENCES users(id) ON DELETE SET NULL
            """))
    yield

    print("Shutting down...")
    await engine.dispose()