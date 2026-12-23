# app.py
from fastapi import FastAPI, Depends, HTTPException, Path, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from lifespan import lifespan

import models, schemas
from dependencies import get_db_session, get_current_user
from decimal import Decimal
from pydantic import AwareDatetime

from services import (
    create_advertisement,
    delete_advertisement,
    get_item,
    list_advertisements,
    update_advertisement,
)
from services import create_user, login_user, update_user, delete_user

app = FastAPI(
    title = 'Advertisement App',
    description = 'A simple advertise application built with FastAPI',
    version = '0.0.1',
    lifespan=lifespan
)

# создаем тип для зависимости сессии
SessionDep = Annotated[AsyncSession, Depends(get_db_session)]
CurrentUserDep = Annotated[models.User, Depends(get_current_user)]
MAX_ID = 2_147_483_647  # Максимум для PostgreSQL integer
ItemId = Annotated[int, Path(ge=1, le=MAX_ID)]


@app.exception_handler(RequestValidationError)
async def validation_error(_request: Request, exc: RequestValidationError):
    # Не возвращаем введенные данные: в них может быть пароль.
    detail = [
        {"loc": error["loc"], "msg": error["msg"], "type": error["type"]}
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": detail})


@app.post('/advertisement', response_model=schemas.CreateAdvertisementResponse, summary='Create advertisement')
async def add_advertisement(
    data: schemas.CreateAdvertisementRequest,
    session: SessionDep,
    current_user: CurrentUserDep
):

    # Используем сервисную функцию
    new_advertisement = await create_advertisement(session, data, current_user.id)

    return schemas.CreateAdvertisementResponse(id=new_advertisement.id)
        

@app.get('/advertisement/{advertisement_id}', response_model=schemas.GetAdvertisementResponse, summary='Get advertisement by ID')
async def get_advertisement(
    advertisement_id: ItemId,
    session: SessionDep
):
    advertisement = await get_item(session, models.Advertisement, advertisement_id)
    # Преобразуем ORM модель в словарь и затем в Pydantic схему
    
    return schemas.GetAdvertisementResponse(**advertisement.to_dict())


@app.get("/advertisement", response_model=list[schemas.GetAdvertisementResponse], summary='Search advertisements')
async def get_advertisement_list(
    session: SessionDep,
    id: int | None = Query(default=None, ge=1, le=MAX_ID),
    title: str | None = None,
    price: Decimal | None = None,
    description: str | None = None,
    author: str | None = None,
    created_at: AwareDatetime | None = None,
    created_from: AwareDatetime | None = None,
    created_to: AwareDatetime | None = None,
):
    items = await list_advertisements(
        session,
        id=id,
        title=title,
        price=price,
        description=description,
        author=author,
        created_at=created_at,
        created_from=created_from,
        created_to=created_to,
    )

    return [item.to_dict() for item in items]


@app.patch('/advertisement/{advertisement_id}', response_model=schemas.UpdateAdvertisementResponse, summary='Update advertisement')
async def patch_advertisement(
    advertisement_id: ItemId,
    update_data: schemas.UpdateAdvertisementRequest,
    session: SessionDep,
    current_user: CurrentUserDep
):
    advertisement = await update_advertisement(session, advertisement_id, update_data, current_user)

    return schemas.UpdateAdvertisementResponse(**advertisement.to_dict())


@app.delete('/advertisement/{advertisement_id}', response_model=schemas.OKResponse, summary='Delete advertisement')
async def remove_advertisement(
    advertisement_id: ItemId,
    session: SessionDep,
    current_user: CurrentUserDep
):
    await delete_advertisement(session, advertisement_id, current_user)

    return schemas.OKResponse()


@app.post("/user", response_model=schemas.CreateUserResponse, status_code=201, summary='Create new user')
async def register_user(data: schemas.CreateUserRequest, session: SessionDep):
    user = await create_user(session, data)

    return schemas.CreateUserResponse(id=user.id)


@app.get("/user", response_model=list[schemas.GetUserResponse], summary='Get user list (admin only)')
async def list_users(session: SessionDep, current_user: CurrentUserDep):
    if current_user.role != "admin":
        raise HTTPException(403, "Недостаточно прав")

    result = await session.scalars(select(models.User).order_by(models.User.id))
    
    return result.all()


@app.get("/user/{user_id}", response_model=schemas.GetUserResponse, summary='Get user by ID')
async def get_user(user_id: ItemId, session: SessionDep):
    user = await get_item(session, models.User, user_id)

    return schemas.GetUserResponse(
        id=user.id,
        username=user.username,
        role=user.role,
    )


@app.patch("/user/{user_id}", response_model=schemas.GetUserResponse, summary='Update user')
async def patch_user(
    user_id: ItemId,
    data: schemas.UpdateUserRequest,
    session: SessionDep,
    current_user: CurrentUserDep,
):
    user = await update_user(session, user_id, data, current_user)

    return schemas.GetUserResponse(
        id=user.id,
        username=user.username,
        role=user.role,
    )


@app.delete("/user/{user_id}", response_model=schemas.OKResponse, summary='Delete user')
async def remove_user(
    user_id: ItemId,
    session: SessionDep,
    current_user: CurrentUserDep,
):
    await delete_user(session, user_id, current_user)

    return schemas.OKResponse()


@app.post("/login", response_model=schemas.LoginResponse, summary='Log in and get token')
async def login(data: schemas.LoginRequest, session: SessionDep):
    token = await login_user(session, data)
    
    return schemas.LoginResponse(token=token.token)
