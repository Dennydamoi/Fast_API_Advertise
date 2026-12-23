from sqlalchemy import select

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from datetime import datetime, UTC, timedelta
from decimal import Decimal

from starlette.concurrency import run_in_threadpool
from uuid import uuid4

import models, schemas
import bcrypt

async def create_advertisement(
    session: AsyncSession,
    item_data: schemas.CreateAdvertisementRequest,
    owner_id: int,
) -> models.Advertisement:
    '''
    Создает объявление и привязывает его к владельцу
    '''
    new_item = models.Advertisement(**item_data.model_dump(), user_id=owner_id)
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
    return new_item

async def get_item(
    session: AsyncSession,
    orm_model,
    item_id: int,
):
    '''
    Ищет запись по ID. Если записи нет, выдаёт 404.
    '''
    item = await session.get(orm_model, item_id)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'{orm_model.__name__} with id {item_id} not found.'
        )
    
    return item


async def list_advertisements(
    session: AsyncSession,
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
        (models.Advertisement.title, title),
        (models.Advertisement.description, description),
        (models.Advertisement.author, author),
    ):
        if value is not None:
            conditions.append(column.icontains(value, autoescape=True))

    # Точное совпадение
    for column, value in (
        (models.Advertisement.id, id),
        (models.Advertisement.price, price),
        (models.Advertisement.created_at, created_at),
    ):
        if value is not None:
            conditions.append(column == value)

    if created_from is not None:
        conditions.append(models.Advertisement.created_at >= created_from)
    if created_to is not None:
        conditions.append(models.Advertisement.created_at < created_to)

    stmt = select(models.Advertisement).where(*conditions)
    result = await session.execute(stmt)

    return result.scalars().all()


def check_owner_or_admin(user: models.User, owner_id: int | None) -> None:
    '''
    Разрешает действие владельцу и админу.
    '''
    if user.role != 'admin' and user.id != owner_id:
        raise HTTPException(403, 'Недостаточно прав')


async def update_advertisement(
    session: AsyncSession,
    item_id: int,
    update_data: schemas.UpdateAdvertisementRequest,
    current_user: models.User,
) -> models.Advertisement:
    '''
    Обновляет запись
    '''
    item = await get_item(session, models.Advertisement, item_id)
    check_owner_or_admin(current_user, item.user_id)

    update_dict = update_data.model_dump(exclude_unset=True)

    for key, value in update_dict.items():
        setattr(item, key, value)

    await session.commit()
    await session.refresh(item)

    return item


async def delete_advertisement(
    session: AsyncSession,
    item_id: int,
    current_user: models.User,
) -> None:
    '''
    Удаляет запись по ID
    '''
    item = await get_item(session, models.Advertisement, item_id)
    check_owner_or_admin(current_user, item.user_id)
    
    await session.delete(item)
    await session.commit()


# User & token
def hash_password(password: str) -> str:
    '''
    Хеширует пароль перед сохранением
    '''
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode(), salt)
    return hashed.decode()


def check_password(password: str, hashed_password: str) -> bool:
    '''
    Проверяет пароль по сохраненному хешу
    '''
    encoded = password.encode()
    if len(encoded) > 72:
        return False
    return bcrypt.checkpw(encoded, hashed_password.encode())


async def save_user(session: AsyncSession) -> None:
    '''
    Сохраняет юзера. Если имя занято, выдаёт 409.
    '''
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise HTTPException(409, "Имя пользователя уже занято") from exc
        raise


async def create_user(
    session: AsyncSession,
    data: schemas.CreateUserRequest,
) -> models.User:
    '''
    Создает юзера
    '''
    user = models.User(
        username=data.username,
        password_hash=await run_in_threadpool(hash_password, data.password),
    )
    session.add(user)

    await save_user(session)

    return user


async def update_user(
    session: AsyncSession,
    user_id: int,
    data: schemas.UpdateUserRequest,
    current_user: models.User,
) -> models.User:
    '''
    Апдейт юзера
    '''
    check_owner_or_admin(current_user, user_id)
    user = await get_item(session, models.User, user_id)

    if data.username is not None:
        user.username = data.username
    if data.password is not None:
        user.password_hash = await run_in_threadpool(hash_password, data.password)

    await save_user(session)

    return user


async def delete_user(
    session: AsyncSession,
    user_id: int,
    current_user: models.User,
) -> None:
    '''
    Удаляет юзера по ID
    '''
    check_owner_or_admin(current_user, user_id)
    user = await get_item(session, models.User, user_id)
    
    await session.delete(user)
    await session.commit()


async def login_user(
    session: AsyncSession,
    data: schemas.LoginRequest,
) -> models.Token:
    '''
    Логинимся
    '''
    user = await session.scalar(
        select(models.User).where(models.User.username == data.username)
    )

    if user is None:
        raise HTTPException(401, "Неверное имя пользователя или пароль")

    if not await run_in_threadpool(check_password, data.password, user.password_hash):
        raise HTTPException(401, "Неверное имя пользователя или пароль")

    token = models.Token(
        token=uuid4(),
        user_id=user.id,
        expires_at=datetime.now(UTC) + timedelta(hours=48),
    )
    session.add(token)
    await session.commit()
    
    return token

