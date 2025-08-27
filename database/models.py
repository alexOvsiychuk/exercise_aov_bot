import datetime
import sqlalchemy as sa
from sqlalchemy import String, ForeignKey, DateTime, Integer
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.ext.asyncio import AsyncAttrs, async_sessionmaker, create_async_engine
from sqlalchemy.types import Date
from config_reader import config


engine = create_async_engine(url=config.db_url)

async_session = async_sessionmaker(engine)


class Base(AsyncAttrs, DeclarativeBase):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now(datetime.timezone.utc))
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.now(datetime.timezone.utc),
        onupdate=datetime.datetime.now(datetime.timezone.utc)
    )

class User(Base):
    __tablename__ = 'users'

    tg_id: Mapped[int] = mapped_column(Integer, unique=True, index=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=True)
    last_name: Mapped[str] = mapped_column(String(100), nullable=True)
    results: Mapped[list["Result"]] = relationship(back_populates="user", cascade="all, delete-orphan")



class Result(Base):
    __tablename__ = "results"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    green_light: Mapped[int] = mapped_column(Integer)
    red_light: Mapped[int] = mapped_column(Integer)
    day: Mapped[datetime.date] = mapped_column(Date, nullable=False)

    green_updated_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    red_updated_at:   Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)

    __table_args__ = (
        sa.UniqueConstraint("user_id", "day", name="uq_results_user_day"),
    )

    user = relationship("User", back_populates="results")


async def db_init():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
