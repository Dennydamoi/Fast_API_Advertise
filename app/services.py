from sqlalchemy import select

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from datetime import datetime
from decimal import Decimal
import models, schemas

async def add_item(
        session: AsyncSession,
        orm_model: type[models.Advertisement],
        item_data: schemas.CreateAdvertisementRequest
) -> models.Advertisement:
    '''
    Универсальная функция для добавления записи в БД
    '''

    new_item = orm_model(**item_data.model_dump())
    session.add(new_item)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        if getattr(exc.orig, 'sqlstate', None) == '23505':
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Item with such data already exists."
            ) from exc
        raise

    await session.refresh(new_item)
    return new_item


async def get_item(
        session: AsyncSession,
        orm_model: type[models.Advertisement],
        item_id: int
) -> models.Advertisement:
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
    orm_model: type[models.Advertisement],
    *,
    id: int | None = None,
    title: str | None = None,
    price: Decimal | None = None,
    description: str | None = None,
    author: str | None = None,
    created_at: datetime | None = None,
    created_from: datetime | None = None,
    created_to: datetime | None = None,
):
    '''
    Поиск по полям
    '''
    if created_from is not None and created_to is not None and created_from >= created_to:
        raise HTTPException(422, 'created_from должен быть раньше created_to')

    conditions = []

    # Поиск по подстроке без учёта регистра
    for column, value in (
        (orm_model.title, title),
        (orm_model.description, description),
        (orm_model.author, author),
    ):
        if value is not None:
            conditions.append(column.icontains(value, autoescape=True))

    # Точное совпадение
    for column, value in (
        (orm_model.id, id),
        (orm_model.price, price),
        (orm_model.created_at, created_at),
    ):
        if value is not None:
            conditions.append(column == value)

    if created_from is not None:
        conditions.append(orm_model.created_at >= created_from)
    if created_to is not None:
        conditions.append(orm_model.created_at < created_to)

    stmt = select(orm_model).where(*conditions)
    result = await session.execute(stmt)

    return result.scalars().all()



async def update_item(
        session: AsyncSession,
        orm_model: type[models.Advertisement],
        item_id: int,
        update_data: schemas.UpdateAdvertisementRequest
) -> models.Advertisement:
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
        orm_model: type[models.Advertisement],
        item_id: int
) -> None:
    '''
    Удаляет запись по ID
    '''
    item = await get_item(session, orm_model, item_id)
    await session.delete(item)
    await session.commit()
