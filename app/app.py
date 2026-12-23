# app.py
from fastapi import FastAPI, Depends, Path, Query
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession

from lifespan import lifespan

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
MAX_ID = 2_147_483_647  # Максимум для PostgreSQL integer
ItemId = Annotated[int, Path(ge=1, le=MAX_ID)]

@app.post('/advertisement', response_model=schemas.CreateAdvertisementResponse, summary='Create advertisement')
async def add_advertisement(
    data: schemas.CreateAdvertisementRequest,
    session: SessionDep
):

    # Используем сервисную функцию
    new_advertisement = await add_item(session, models.Advertisement, data)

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
    items = await get_item_lst(
        session,
        models.Advertisement,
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
    session: SessionDep
):
    advertisement = await update_item(session, models.Advertisement, advertisement_id, update_data)

    return schemas.UpdateAdvertisementResponse(**advertisement.to_dict())


@app.delete('/advertisement/{advertisement_id}', response_model=schemas.OKResponse, summary='Delete advertisement')
async def remove_advertisement(
    advertisement_id: ItemId,
    session: SessionDep
):
    await delete_item(session, models.Advertisement, advertisement_id)

    return schemas.OKResponse()
