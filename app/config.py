import os
from dotenv import load_dotenv
from sqlalchemy import URL

load_dotenv() # Load environment variables from a .env file

class Config:
    POSTGRES_USER = os.getenv('POSTGRES_USER') or 'postgres'
    POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD') or None
    POSTGRES_DB = os.getenv('POSTGRES_DB') or 'postgres'
    POSTGRES_HOST = os.getenv('POSTGRES_HOST', 'localhost')  # Default to localhost if not set
    POSTGRES_PORT = os.getenv('POSTGRES_PORT', '5432')  # Default to 5432 if not set

    DATABASE_URL = URL.create(
        'postgresql+asyncpg',
        username=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        host=POSTGRES_HOST,
        port=int(POSTGRES_PORT),
        database=POSTGRES_DB,
    )

config = Config()