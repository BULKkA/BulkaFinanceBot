from aiogram import Router
from aiogram.filters import Command, Text
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.bot.db import crud
from app.bot.db.session import AsyncSessionLocal
from app.bot.keyboards.reply import main_menu_keyboard
from app.bot.states.expense_states import CategoryStates

router = Router()


@router.message(Command(commands=["categories"]))
@router.message(Text(text="⚙️ Категории"))
async def categories_menu(message: Message) -> None:
    async with AsyncSessionLocal() as session:
        user = await crud.get_or_create_user(
            session,
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name,
        )
        categories = await crud.list_categories(session, user.id)
    text = "Категории:\n" + "\n".join(f"- {category.name}" for category in categories)
    text += "\n\nОтправь название новой категории, чтобы добавить ее или нажми /add_category."
    await message.answer(text, reply_markup=main_menu_keyboard())


@router.message(Command(commands=["add_category"]))
@router.message(Text(text="Добавить категорию"))
async def add_category_start(message: Message, state: FSMContext) -> None:
    await message.answer("Напиши название новой категории:")
    await state.set_state(CategoryStates.waiting_name)


@router.message(Text(), CategoryStates.waiting_name)
async def add_category(message: Message, state: FSMContext) -> None:
    name = message.text.strip()
    if not name:
        await message.answer("Название категории не может быть пустым.")
        return
    async with AsyncSessionLocal() as session:
        user = await crud.get_or_create_user(
            session,
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name,
        )
        await crud.create_category(session, name=name, owner_id=user.id)
    await message.answer(f"Категория '{name}' сохранена.", reply_markup=main_menu_keyboard())
    await state.clear()
