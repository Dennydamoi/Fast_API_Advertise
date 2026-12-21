# app/dependencies.py
from database import AsyncSessionLocal
from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import models


async def get_db_session():
    async with AsyncSessionLocal() as session:
        yield session


async def get_current_user(
    session: Annotated[AsyncSession, Depends(get_db_session)],
    x_token: str | None = Header(default=None, alias="x-token"),
) -> models.User:
    try:
        token = UUID(x_token or "")
    except ValueError:
        raise HTTPException(403, "Требуется действующий токен") from None

    user = await session.scalar(
        select(models.User)
        .join(models.Token, models.Token.user_id == models.User.id)
        .where(
            models.Token.token == token,
            models.Token.expires_at > datetime.now(UTC),
        )
    )

    if user is None:
        raise HTTPException(403, "Требуется действующий токен")

    return user
