import json
import logging
from fastapi import FastAPI, HTTPException, Depends
import uvicorn
from fastapi import Request
from time import perf_counter
# from sqlalchemy.orm import Session
from starlette import status
from sqlalchemy.ext.asyncio import AsyncSession
import httpx
from database import async_get_db
import os
from pathlib import Path
from dotenv import load_dotenv

import crud
from schemas import UserOut, UserIn, UserUpdate, OrderOut, BitcoinPriceOut
from fastapi.responses import HTMLResponse

app = FastAPI()


@app.get("/", response_class=HTMLResponse)
def greeting():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Антон Викторович</title>
    </head>
    <body>
        <h1>ПРИВЕТСТВУЮ ВАС!!!</h1>
        <h2>АНТОН ВИКТОРОВИЧ</h2>
        <p>Добро пожаловать в мой FastAPI-проект.</p>
    </body>
    </html>
    """


env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

COINGECKO_API_KEY = os.getenv("COINGECKO_API_KEY")

if not COINGECKO_API_KEY:
    raise RuntimeError("Не найден COINGECKO_API_KEY в .env")



#
# users = {
#
#     "Anton": 1200,
#
#     "Max": 500,
#
#     "Ivan": 7000,
#
#     "Maria": 150,
#
#     "Olga": 3000,
#
# }
#
#
# def process_users(users):
#     for name, balance in users.items():
#         if balance < 500:
#             print(f"{name} : low")
#         elif balance <= 3000:
#             print(f"{name} : normal")
#         else:
#             print(f"{name} : high")
#
#
# process_users(users)
#
# all_users = session.execute(select(User).where(User.id == 2))
# user = all_users.scalars().first()
# print(user)
#
# getname = session.execute(select(User).where(User.name == "Max"))
# getuser = getname.scalars().first()
# print(getuser)
#
# twoname = session.execute(select(User).where(
#     or_(User.name == "Max", User.name == "Ivan")))
# gettwoname = twoname.scalars().all()
#
# inname = session.execute(select(User).where(User.name.in_(['Max', 'Ivan', 'Vasya'])))
# getinname = inname.scalars().all()
#
# userandid = session.execute(select(User).where(and_(User.id > 3,
#                                                     User.name.in_(['Max', 'Ivan', 'Vasya'])
#                                                     )
#                                                )
#                             )
# getuerandid = userandid.scalars().all()
#
# upduser = session.execute(update(User)
#                           .where(User.id == 2).values(name="Anton"))
#
# uppus = session.execute(update(User).
#                         where(User.id == 3).values(name='Vasya'))
#
# uppduser = session.execute(update(User)
#                            .where(User.id == 5).values(name='Max'))
# session.commit()
#
# deluser = session.execute(delete(User).where(User.id == 5))
# session.commit()


logger = logging.getLogger(__name__)


@app.get("/bitcoin", response_model=BitcoinPriceOut, status_code=status.HTTP_200_OK)
async def get_bitcoin_price():
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                "https://api.coingecko.com/api/v3/simple/price",
                params={
                    "ids": "bitcoin",
                    "vs_currencies": "usd"
                },
                headers={
                    "x-cg-demo-api-key": COINGECKO_API_KEY
                },
                timeout=10.0
            )
            response.raise_for_status()
            data = response.json()

        except json.JSONDecodeError:
            raise HTTPException(status_code=502, detail="Внешний API вернул некорректный JSON")

        except httpx.TimeoutException:
            logging.exception(f"ошибка таймаута при запросе к CoinGecko")
            raise HTTPException(
                status_code=503,
                detail="Биржа не отвечает"
            )

        except httpx.HTTPError:
            raise HTTPException(
                status_code=502,
                detail="Ошибка при обращении к бирже"
            )
        bitcoin = data.get("bitcoin")
        if bitcoin is None:
            raise HTTPException(status_code=502, detail="в ответе API не нашел bitcoin")

        usd = bitcoin.get("usd")
        if usd is None or not isinstance(usd, (int, float)):
            raise HTTPException(status_code=502, detail="не коректная цена в API ответе")
    return {"bitcoin_price": usd}


@app.get("/users/{user_id}", response_model=UserOut, status_code=status.HTTP_200_OK)
async def get_user(user_id: int, db: AsyncSession = Depends(async_get_db)):
    user = await crud.get_user_by_id(user_id=user_id, db=db)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.get("/users", response_model=list[UserOut], status_code=status.HTTP_200_OK)
async def get_users(
        db: AsyncSession = Depends(async_get_db),
        skip=0,
        limit=10):
    return await (crud.get_users_paginated
                  (db=db,
                   skip=skip,
                   limit=limit)
                  )


@app.get("/users/search/{name}", response_model=list[UserOut], status_code=status.HTTP_200_OK)
async def get_user_search(name: str, db: AsyncSession = Depends(async_get_db)):
    return await crud.find_user(name=name, db=db)


@app.get("/users/search-prefix/{prefix}", response_model=list[UserOut], status_code=status.HTTP_200_OK)
async def get_user_by_prefix(prefix: str, db: AsyncSession = Depends(async_get_db)):
    return await crud.find_user_by_prefix(prefix=prefix, db=db)


@app.get("/users/search-like/{part}", response_model=list[UserOut], status_code=status.HTTP_200_OK)
async def get_user_like(part: str, db: AsyncSession = Depends(async_get_db)):
    return await crud.find_user_by_an(an=part, db=db)


@app.get('/order/{order_id}/user', response_model=UserOut, status_code=status.HTTP_200_OK)
async def get_order_user(order_id: int, db: AsyncSession = Depends(async_get_db)):
    user = await crud.get_order_user(order_id=order_id, db=db)
    if user is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return user


@app.get('/orders/{order_id}', response_model=OrderOut, status_code=status.HTTP_200_OK)
async def get_order(order_id: int, db: AsyncSession = Depends(async_get_db)):
    order = await crud.get_order_by_id(order_id=order_id, db=db)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@app.middleware("http")
async def timing_middleware(request: Request, call_next):
    start_time = perf_counter()
    response = await call_next(request)
    end_time = perf_counter()

    print(f"Выпполнение запроса составило {end_time - start_time:.2f}")
    return response


@app.post('/users', response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserIn, db: AsyncSession = Depends(async_get_db)):
    return await crud.create_user(name=user.name, email=user.email, db=db)


@app.delete('/users/{user_id}', response_model=UserOut, status_code=status.HTTP_200_OK)
async def delete_user(user_id: int, db: AsyncSession = Depends(async_get_db)):
    user = await crud.delete_user(user_id=user_id, db=db)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.put('/users/{user_id}', response_model=UserOut, status_code=status.HTTP_200_OK)
async def update_user(user_id: int, user: UserIn, db: AsyncSession = Depends(async_get_db)):
    up_user = await crud.update_user(user_id=user_id, name=user.name, email=user.email, db=db)
    if up_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return up_user


@app.patch('/users/{user_id}', response_model=UserOut, status_code=status.HTTP_200_OK)
async def patch_user(user_id: int, user: UserUpdate, db: AsyncSession = Depends(async_get_db)):
    updated_user = await crud.patch_user(user_id=user_id, user=user, db=db)
    if updated_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return updated_user


@app.get("/users/{user_id}/orders", response_model=list[OrderOut], status_code=status.HTTP_200_OK)
async def get_user_orders(user_id: int, db: AsyncSession = Depends(async_get_db)):
    orders = await crud.get_user_orders(user_id=user_id, db=db)
    if orders is None:
        raise HTTPException(status_code=404, detail="Orders not found")
    return orders


if __name__ == '__main__':
    uvicorn.run(app, host="127.0.0.1", port=8010)

# find_user = session.execute(select(User).where(User.id == 2))
# user_get = find_user.scalars().first() -> потом в круд перенесём
