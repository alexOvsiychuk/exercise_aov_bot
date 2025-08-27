
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

async def exercise_keyboard():
    kb_buttons = []
    bt_green_light = InlineKeyboardButton(
        text="✅",
        callback_data="light:green"
    )
    bt_red_light = InlineKeyboardButton(
        text="❌",
        callback_data="light:red"
    )
    results = InlineKeyboardButton(
        text="📊 Результаты",
        callback_data="results"
    )
    today_results = InlineKeyboardButton(
        text="📊 Результаты за сегодня",
        callback_data="today_results"
    )

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [bt_green_light, bt_red_light],
            [results],
            [today_results],
        ]
    )

    return kb
