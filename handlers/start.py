from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from database.requests.users import add_user
from keyboards import exercise


router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    if message.from_user:
        await add_user(
            message.from_user.id,
            message.from_user.first_name,
            message.from_user.last_name)
        kb = await exercise.exercise_keyboard()
        await message.answer(f"Привет {message.from_user.full_name}!", reply_markup=kb)
    else:
        await message.answer("Привет!")

