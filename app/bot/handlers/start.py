from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.bot.db.crud import get_or_create_user
from app.bot.db.session import AsyncSessionLocal
from app.bot.keyboards.reply import main_menu_keyboard

router = Router()


@router.message(Command(commands=["start", "help"]))
async def start_handler(message: Message) -> None:
    async with AsyncSessionLocal() as session:
        await get_or_create_user(
            session,
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name,
        )
    text = (
        "Привет! Я бот для учета личных и групповых расходов.\n"
        "Используй клавиатуру для создания расходов и получения отчетов."
    )
    await message.answer(text, reply_markup=main_menu_keyboard())
