from database.models import async_session, User
from typing import Optional
import datetime
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

async def add_user(tg_id: int, first_name: Optional[str], last_name: Optional[str]):
    async with async_session() as session:
        exists = await session.scalar(
            select(User).where(User.tg_id == tg_id)
        )
        if exists:
            return True

        user = User(
            tg_id=tg_id,
            first_name=first_name,
            last_name=last_name
        )
        session.add(user)
        try:
            await session.commit()
        except IntegrityError:
            await session.rollback()
    return True

async def find_user_by_tg_id(tg_id: int):
    async with async_session() as session:
        result = await session.scalar(
            select(User).where(User.tg_id == tg_id)
        )
        return result
