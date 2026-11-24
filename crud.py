from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
# from sqlalchemy.orm import Session
from sqlalchemy.orm import selectinload

from models import User, Order
from schemas import UserUpdate


async def get_user_by_id(user_id: int, db: AsyncSession):
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalars().first()


async def get_all_users(db: AsyncSession):
    result = await db.execute(select(User))
    return result.scalars().all()


async def get_users_paginated(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 10
        ):
    result = await (db.execute
        (select(User).
        offset(skip).
        limit(limit))
        )
    return result.scalars().all()


async def get_order_user(order_id: int, db: AsyncSession):
    result = await db.execute(
        select(Order).
        options(selectinload(Order.user)).
        where(Order.id == order_id)
    )
    order = result.scalars().first()

    if order is None:
        return None

    return order.user


async def get_order_by_id(order_id: int, db: AsyncSession):
    result = await db.execute(select(Order).
                              options(selectinload(Order.user)).
                              where(Order.id == order_id))
    order = result.scalars().first()
    return order


async def create_user(name: str, email: str, db: AsyncSession):
    user = User(name=name, email=email)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def update_user(user_id: int, name: str, email: str, db: AsyncSession):
    user = await db.execute(select(User).
                            where(User.id == user_id))
    user = user.scalars().first()
    if user is None:
        return None
    user.name = name
    user.email = email
    await db.commit()
    await db.refresh(user)
    return user


async def delete_user(user_id: int, db: AsyncSession):
    user = await db.execute(select(User).where(User.id == user_id))
    user = user.scalars().first()
    if user is None:
        return None
    await db.delete(user)
    await db.commit()
    return user


async def patch_user(user_id: int, user: UserUpdate, db: AsyncSession):
    data = user.model_dump(exclude_unset=True)
    # exclude_none=True не позволяет передать None в CRUD, но может лишить возможности очищать nullable-поля., exclude_defaults=True)

    user = await db.execute(select(User).where(User.id == user_id))
    user = user.scalars().first()
    if user is None:
        return None
    if not data:
        return user
    for key, value in data.items():
        setattr(user, key, value)
    await db.commit()
    await db.refresh(user)
    return user


async def find_user(name: str, db: AsyncSession):
    users = await db.execute(select(User).where(User.name == name))
    find_users = users.scalars().all()
    return find_users


async def find_user_by_like_name(name: str, db: AsyncSession):
    result = await db.execute(
        select(User).where(User.name.like(name + "%"))
    )
    name_like = result.scalars().all()
    return name_like


async def find_user_by_prefix(prefix: str, db: AsyncSession):
    result = await db.execute(
        select(User)
        .where(User.name.like(prefix + "%"))
        .limit(5)
    )
    find_users = result.scalars().all()
    return find_users


async def find_user_by_an(an: str, db: AsyncSession):
    result = await db.execute(select(User).
                              where(User.name.
                                    ilike("%" + an + "%")))
    user_an = result.scalars().all()
    return user_an


async def get_user_orders(user_id: int, db: AsyncSession):
    result = await db.execute(select(User).
                              options(selectinload(User.orders)).
                              where(User.id == user_id))
    user = result.scalars().first()
    if user is None:
        return None
    return user.orders
