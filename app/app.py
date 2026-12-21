# app.py
from fastapi import FastAPI, Depends, HTTPException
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


@app.post('/advertisement', response_model=schemas.CreateAdvResponse, summary='Create new Adv')
async def create_Adv(
    Adv_data: schemas.CreateAdvRequest,
    session: SessionDep,
    current_user: CurrentUserDep
):

    # Используем сервисную функцию
    new_Adv = await create_advertisement(session, Adv_data, current_user.id)

    return schemas.CreateAdvResponse(id=new_Adv.id)
        

@app.get('/advertisement/{advertisement_id}', response_model=schemas.GetAdvResponse, summary='Get an Adv item by ID')
async def get_Adv(
    advertisement_id: int,
    session: SessionDep
):
    Adv = await get_item(session, models.Adv, advertisement_id)
    # Преобразуем ORM модель в словарь и затем в Pydantic схему
    
    return schemas.GetAdvResponse(**Adv.to_dict())


@app.get("/advertisement", response_model=list[schemas.GetAdvResponse], summary='Get list by columns')
async def get_Adv_lst(
    session: SessionDep,
    id: int | None = None,
    title: str | None = None,
    price: Decimal | None = None,
    description: str | None = None,
    author: str | None = None,
    created_at: AwareDatetime | None = None,
):
    items = await list_advertisements(
        session,
        id=id,
        title=title,
        price=price,
        description=description,
        author=author,
        created_at=created_at,
    )

    return [item.to_dict() for item in items]


@app.patch('/advertisement/{advertisement_id}', response_model=schemas.UpdateAdvResponse, summary='Update Adv')
async def update_Adv(
    advertisement_id: int,
    update_data: schemas.UpdateAdvRequest,
    session: SessionDep,
    current_user: CurrentUserDep
):
    updated_Adv = await update_advertisement(session, advertisement_id, update_data, current_user)

    return schemas.UpdateAdvResponse(**updated_Adv.to_dict())


@app.delete('/advertisement/{advertisement_id}', response_model=schemas.OKResponse, summary='Delete adv')
async def delete_Adv(
    advertisement_id: int,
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
async def get_user(user_id: int, session: SessionDep):
    user = await get_item(session, models.User, user_id)

    return schemas.GetUserResponse(
        id=user.id,
        username=user.username,
        role=user.role,
    )


@app.patch("/user/{user_id}", response_model=schemas.GetUserResponse, summary='Update user')
async def patch_user(
    user_id: int,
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
    user_id: int,
    session: SessionDep,
    current_user: CurrentUserDep,
):
    await delete_user(session, user_id, current_user)

    return schemas.OKResponse()


@app.post("/login", response_model=schemas.LoginResponse, summary='Log in and get token')
async def login(data: schemas.LoginRequest, session: SessionDep):
    token = await login_user(session, data)
    
    return schemas.LoginResponse(token=token.token)
