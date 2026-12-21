from sqlalchemy import select

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from asyncpg.exceptions import UniqueViolationError
from datetime import datetime, timezone
from decimal import Decimal
import models, schemas

async def add_item(
        session: AsyncSession,
        orm_model: type[models.Adv],
        item_data: schemas.CreateAdvRequest
) -> models.Adv:
    '''
    Универсальная функция для добавления записи в БД
    '''

    new_item = orm_model(**item_data.model_dump())
    session.add(new_item)
    try:
        await session.commit()
        await session.refresh(new_item)
        return new_item
    except IntegrityError as e:
        await session.rollback()
        # Проверяем является ли ошибка нарушением универсальности
        if isinstance(e.orig, UniqueViolationError) and e.orig.pgcode == '23305':
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Item with such data already exists."
            )
        else:
            # Если это другая ошибка целостности, прописываем ее дальше
            raise e


async def get_item(
        session: AsyncSession,
        orm_model: type[models.Adv],
        item_id: int
) -> models.Adv:
    '''
    Получет запись по ID или выброс 404
    '''
    stmt = select(orm_model).where(orm_model.id == item_id)
    result = await session.execute(stmt)
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'{orm_model.__name__} with id {item_id} not found.'
        )
    
    return item


async def get_item_lst(
    session: AsyncSession,
    orm_model: type[models.Adv],
    *,
    id: int | None = None,
    title: str | None = None,
    price: Decimal | None = None,
    description: str | None = None,
    author: str | None = None,
    created_at: datetime | None = None,
):
    '''
    Поиск по полям
    '''
    conditions = []

    # поиск str.
    for column, value in (
        (orm_model.title, title),
        (orm_model.description, description),
        (orm_model.author, author),
    ):
        if value is not None:
            conditions.append(column.icontains(value, autoescape=True))

    # поиск int, dec.
    for column, value in (
        (orm_model.id, id),
        (orm_model.price, price),
        (orm_model.created_at, created_at),
    ):
        if value is not None:
            conditions.append(column == value)

    stmt = select(orm_model).where(*conditions)
    result = await session.execute(stmt)

    return result.scalars().all()



async def update_item(
        session: AsyncSession,
        orm_model: type[models.Adv],
        item_id: int,
        update_data: schemas.UpdateAdvRequest
) -> models.Adv:
    '''
    Обновляет запись
    '''

    item = await get_item(session, orm_model, item_id)

    update_dict = update_data.model_dump(exclude_unset=True)

    for key, value in update_dict.items():
        setattr(item, key, value)

    await session.commit()
    await session.refresh(item)

    return item


async def delete_item(
        session: AsyncSession,
        orm_model: type[models.Adv],
        item_id: int
) -> None:
    '''
    Удаляет запись по ID
    '''
    item = await get_item(session, orm_model, item_id)
    await session.delete(item)
    await session.commit()
