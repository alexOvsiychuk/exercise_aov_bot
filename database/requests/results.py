from database.models import Result, User, async_session
from database.requests.users import find_user_by_tg_id
from sqlalchemy import select
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from zoneinfo import ZoneInfo
from datetime import datetime, timedelta



async def list_results_by_user(user_tg_id: int):
    async with async_session() as session:
        result = await session.execute(
            select(Result).where(Result.user_id == select(User.id).where(User.tg_id == user_tg_id).scalar_subquery())
        )
        return result.scalars().all()


KYIV = ZoneInfo("Europe/Kyiv")

COOLDOWN = timedelta(hours=1)

def now_utc() -> datetime:
     return datetime.utcnow()

async def add_result(user_id: int, light_key: str) -> dict:
    async with async_session() as session:
        user = await find_user_by_tg_id(user_id)
        if not user:
            raise ValueError(f"User not found: {user_id}")

        today = datetime.now(KYIV).date()

        ins = sqlite_insert(Result).values(
            user_id=user.id,
            day=today,
            green_light=0,
            red_light=0,
            green_updated_at=None,
            red_updated_at=None,
        ).on_conflict_do_nothing(index_elements=["user_id", "day"])
        await session.execute(ins)

        result = await session.scalar(
            select(Result).where(Result.user_id == user.id, Result.day == today)
        )
        if not result:
            raise RuntimeError("Failed to fetch/create today's Result row")

        now = now_utc()

        if light_key == "green":
            last = result.green_updated_at
            has_cooldown = last and (now - last) < COOLDOWN
            result.green_light = (result.green_light or 0) + 1
            result.green_updated_at = now
            new_value = result.green_light
            await session.commit()
            return {"updated": True, "cooldown_left": has_cooldown, "new_value": new_value}

        elif light_key == "red":
            last = result.red_updated_at
            has_cooldown = last and (now - last) < COOLDOWN
            result.red_light = (result.red_light or 0) + 1
            result.red_updated_at = now
            new_value = result.red_light
            await session.commit()
            return {"updated": True, "cooldown_left": has_cooldown, "new_value": new_value}

        else:
            raise ValueError(f"Unknown light_key: {light_key}")



async def get_today_result(user_tg_id: int):
    async with async_session() as session:
        user = await find_user_by_tg_id(user_tg_id)
        if not user: return None
        today = datetime.now(KYIV).date()
        q = select(Result).where(Result.user_id == user.id, Result.day == today)
        return await session.scalar(q)
