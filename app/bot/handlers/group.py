from typing import Optional

from aiogram import Router
from aiogram.filters import Command, Text
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.bot.db import crud
from app.bot.db.session import AsyncSessionLocal
from app.bot.keyboards.reply import main_menu_keyboard
from app.bot.states.expense_states import GroupStates

router = Router()


@router.message(Command(commands=["groups"]))
@router.message(Text(text="👥 Группы"))
async def groups_menu(message: Message) -> None:
    await message.answer(
        "Управление группами:\n"
        "- Создать группу\n"
        "- Добавить участника\n"
        "- Мои группы\n"
        "Отправь команду или кнопку.",
        reply_markup=main_menu_keyboard(),
    )


@router.message(Text(text="Создать группу"))
async def create_group_start(message: Message, state: FSMContext) -> None:
    await message.answer("Напиши название новой группы:")
    await state.set_state(GroupStates.waiting_name)


@router.message(GroupStates.waiting_name)
async def create_group_name(message: Message, state: FSMContext) -> None:
    name = message.text.strip()
    if not name:
        await message.answer("Название группы не может быть пустым.")
        return
    async with AsyncSessionLocal() as session:
        user = await crud.get_or_create_user(
            session,
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name,
        )
        existing = await crud.get_group_by_name(session, name)
        if existing:
            await message.answer("Группа с таким именем уже существует. Выбери другое имя.")
            return
        await crud.create_group(session, name=name, owner_id=user.id)
    await message.answer(f"Группа '{name}' создана.", reply_markup=main_menu_keyboard())
    await state.clear()


@router.message(Text(text="Добавить участника"))
async def add_member_start(message: Message, state: FSMContext) -> None:
    await message.answer(
        "Отправь имя группы и через пробел Telegram ID или @username пользователя.\n"
        "Пример: MyRoom @ivan"
    )
    await state.set_state(GroupStates.waiting_member)


@router.message(GroupStates.waiting_member)
async def add_member(message: Message, state: FSMContext) -> None:
    parts = message.text.strip().split()
    if len(parts) < 2:
        await message.answer("Нужно указать имя группы и @username или telegram_id.")
        return
    group_name = parts[0]
    user_identifier = parts[1]
    async with AsyncSessionLocal() as session:
        group = await crud.get_group_by_name(session, group_name)
        if not group:
            await message.answer("Группа не найдена.")
            return
        if user_identifier.startswith("@"):
            member = await crud.get_user_by_username(session, user_identifier[1:])
        else:
            try:
                member = await crud.get_user_by_telegram_id(session, int(user_identifier))
            except ValueError:
                member = None
        if not member:
            await message.answer(
                "Пользователь не найден. Пусть пользователь сначала запустит бота."
            )
            return
        await crud.add_user_to_group(session, group, member)
    await message.answer(
        f"Пользователь добавлен в группу '{group_name}'.",
        reply_markup=main_menu_keyboard(),
    )
    await state.clear()


@router.message(Text(text="Мои группы"))
async def list_groups(message: Message) -> None:
    async with AsyncSessionLocal() as session:
        user = await crud.get_or_create_user(
            session,
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name,
        )
        groups = await crud.get_user_groups(session, user.id)
    if not groups:
        await message.answer("У тебя пока нет групп.", reply_markup=main_menu_keyboard())
        return
    text = "Твои группы:\n" + "\n".join(f"- {group.name}" for group in groups)
    await message.answer(text, reply_markup=main_menu_keyboard())
