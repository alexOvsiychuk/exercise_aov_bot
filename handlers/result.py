from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram import Bot
from database.requests import results

from datetime import timedelta

router = Router()


@router.callback_query(F.data.startswith("light:"))
async def handle_result(callback_query: CallbackQuery, bot: Bot):
    if callback_query.data is None:
        await callback_query.answer("❌ Error: There is no serial number in the callback data.")
        return

    light_key = callback_query.data.split(":", 1)[1]

    result = await results.add_result(callback_query.from_user.id, light_key)
    if result["updated"]:
        icon = "✅" if light_key == "green" else "❌"
        if result["cooldown_left"] and light_key == "green":
            message = f"{icon} Вы молодец"
            await bot.send_message(callback_query.from_user.id, message)
        elif result["cooldown_left"] and light_key == "red":
            message = f"{icon} Не молодец"
            await bot.send_message(callback_query.from_user.id, message)
        await callback_query.answer("Защитано")


@router.callback_query(F.data.startswith("results"))
async def result_list(callback_query: CallbackQuery, bot: Bot):
    if callback_query.data is None:
        await callback_query.answer("❌ Error")
        return

    result_list = await results.list_results_by_user(callback_query.from_user.id)
    bot_message = "📊 Ваши результаты за все время:\n\n"
    for result in result_list:
        bot_message += f"{result.day}  ✅ - {result.green_light} | ❌ - {result.red_light}\n"

    await bot.send_message(callback_query.from_user.id, bot_message)
    await callback_query.answer("")

@router.callback_query(F.data.startswith("today_results"))
async def result_today(callback_query: CallbackQuery, bot: Bot):
    if callback_query.data is None:
        await callback_query.answer("❌ Error")
        return

    result = await results.get_today_result(callback_query.from_user.id)
    if not result:
        await bot.send_message(callback_query.from_user.id, "📊 У вас нет результатов за сегодня.")
        await callback_query.answer("")
        return

    bot_message = f"📊 Ваши результаты за сегодня:\n\n"
    bot_message += f"{result.day}  ✅ - {result.green_light} | ❌ - {result.red_light}\n"

    await bot.send_message(callback_query.from_user.id, bot_message)
    await callback_query.answer("")
