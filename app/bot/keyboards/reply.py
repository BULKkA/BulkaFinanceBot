from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Добавить расход")],
            [KeyboardButton(text="📊 Отчет за неделю"), KeyboardButton(text="📈 Отчет за месяц")],
            [KeyboardButton(text="⚙️ Категории"), KeyboardButton(text="👥 Группы")],
        ],
        resize_keyboard=True,
        one_time_keyboard=False,
    )
    return keyboard


def group_menu_keyboard() -> ReplyKeyboardMarkup:
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Создать группу")],
            [KeyboardButton(text="Добавить участника")],
            [KeyboardButton(text="Мои группы")],
            [KeyboardButton(text="Назад")],
        ],
        resize_keyboard=True,
        one_time_keyboard=False,
    )
    return keyboard
