# app.py
from fastapi import FastAPI, Header, Depends, HTTPException, status
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession

from lifespan import lifespan
from database import AsyncSessionLocal, engine, Base
import models, schemas
from dependencies import get_db_session
from decimal import Decimal
from pydantic import AwareDatetime

from services import add_item, delete_item, get_item, update_item, get_item_lst


app = FastAPI(
    title = 'Advertisement App',
    description = 'A simple advertise application built with FastAPI',
    version = '0.0.1',
    lifespan=lifespan
)

# создаем тип для зависимости сессии
SessionDep = Annotated[AsyncSession, Depends(get_db_session)]

@app.post('/advertisement', response_model=schemas.CreateAdvResponse, summary='Create new Adv')
async def create_Adv(
    Adv_data: schemas.CreateAdvRequest,
    session: SessionDep
):

    # Используем сервисную функцию
    new_Adv = await add_item(session, models.Adv, Adv_data)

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
    items = await get_item_lst(
        session,
        models.Adv,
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
    session: SessionDep
):
    updated_Adv = await update_item(session, models.Adv, advertisement_id, update_data)

    return schemas.UpdateAdvResponse(**updated_Adv.to_dict())


@app.delete('/advertisement/{advertisement_id}', response_model=schemas.OKResponse, summary='Delete adv')
async def delete_Adv(
    advertisement_id: int,
    session: SessionDep
):
    await delete_item(session, models.Adv, advertisement_id)

    return schemas.OKResponse()
