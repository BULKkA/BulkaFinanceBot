from typing import List

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def category_buttons(categories: List[tuple]) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(row_width=2)
    for category_id, name in categories:
        keyboard.add(InlineKeyboardButton(text=name, callback_data=f"category:{category_id}"))
    keyboard.add(InlineKeyboardButton(text="➕ Новая категория", callback_data="new_category"))
    keyboard.add(InlineKeyboardButton(text="Отмена", callback_data="cancel"))
    return keyboard


def group_buttons(groups: List[tuple]) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(row_width=1)
    for group_id, name in groups:
        keyboard.add(InlineKeyboardButton(text=name, callback_data=f"group:{group_id}"))
    keyboard.add(InlineKeyboardButton(text="Отмена", callback_data="cancel"))
    return keyboard


def report_type_buttons() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(row_width=1)
    keyboard.add(InlineKeyboardButton(text="Личный отчет", callback_data="report:personal"))
    keyboard.add(InlineKeyboardButton(text="Групповой отчет", callback_data="report:group"))
    keyboard.add(InlineKeyboardButton(text="Отмена", callback_data="cancel"))
    return keyboard


def personal_or_group_buttons(group_exists: bool) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(row_width=1)
    keyboard.add(InlineKeyboardButton(text="Личный расход", callback_data="expense:personal"))
    if group_exists:
        keyboard.add(InlineKeyboardButton(text="Групповой расход", callback_data="expense:group"))
    keyboard.add(InlineKeyboardButton(text="Отмена", callback_data="cancel"))
    return keyboard
