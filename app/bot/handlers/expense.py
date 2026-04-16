from decimal import Decimal
from typing import Optional

from aiogram import Router
from aiogram.filters import Command, Text
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.db import crud
from app.bot.db.session import AsyncSessionLocal
from app.bot.keyboards import inline
from app.bot.keyboards.reply import main_menu_keyboard
from app.bot.states.expense_states import ExpenseStates

router = Router()


@router.message(Command(commands=["add_expense"]))
@router.message(Text(text="➕ Добавить расход"))
async def add_expense_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Укажи сумму расхода в рублях:")
    await state.set_state(ExpenseStates.waiting_amount)


@router.message(ExpenseStates.waiting_amount)
async def expense_amount(message: Message, state: FSMContext) -> None:
    try:
        amount = Decimal(message.text.replace(",", "."))
        if amount <= 0:
            raise ValueError
    except Exception:
        await message.answer("Неверный формат суммы. Введи число, например 1250.50")
        return

    await state.update_data(amount=amount)
    async with AsyncSessionLocal() as session:
        user = await crud.get_or_create_user(
            session,
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name,
        )
        categories = await crud.list_categories(session, user.id)
        groups = await crud.get_user_groups(session, user.id)
    buttons = [(category.id, category.name) for category in categories]
    await message.answer("Выбери категорию:", reply_markup=inline.category_buttons(buttons))
    await state.update_data(has_groups=bool(groups))
    await state.set_state(ExpenseStates.waiting_category)


@router.callback_query(Text(startswith="category:"), ExpenseStates.waiting_category)
async def expense_category(query: CallbackQuery, state: FSMContext) -> None:
    await query.answer()
    category_id = int(query.data.split(":", 1)[1])
    await state.update_data(category_id=category_id)
    data = await state.get_data()
    if data.get("has_groups"):
        await query.message.answer(
            "Выбери личный или групповой расход:",
            reply_markup=inline.personal_or_group_buttons(True),
        )
        await state.set_state(ExpenseStates.waiting_group)
        return
    await query.message.answer(
        "Если хочешь, добавь комментарий к расходу. Отправь текст или /skip для пропуска."
    )
    await state.update_data(group_id=None)
    await state.set_state(ExpenseStates.waiting_comment)


@router.callback_query(Text("expense:personal"), ExpenseStates.waiting_group)
async def expense_personal(query: CallbackQuery, state: FSMContext) -> None:
    await query.answer()
    await state.update_data(group_id=None)
    await query.message.answer(
        "Если хочешь, добавь комментарий к расходу. Отправь текст или /skip для пропуска."
    )
    await state.set_state(ExpenseStates.waiting_comment)


@router.callback_query(Text("expense:group"), ExpenseStates.waiting_group)
async def expense_group(query: CallbackQuery, state: FSMContext) -> None:
    await query.answer()
    async with AsyncSessionLocal() as session:
        user = await crud.get_user_by_telegram_id(session, query.from_user.id)
        groups = await crud.get_user_groups(session, user.id) if user else []
    if not groups:
        await query.message.answer("У тебя нет групп. Создай группу в разделе Группы.")
        await state.clear()
        return
    await query.message.answer(
        "Выбери группу для расхода:",
        reply_markup=inline.group_buttons([(group.id, group.name) for group in groups]),
    )
    await state.set_state(ExpenseStates.waiting_group)


@router.callback_query(Text(startswith="group:"), ExpenseStates.waiting_group)
async def expense_group_selected(query: CallbackQuery, state: FSMContext) -> None:
    await query.answer()
    group_id = int(query.data.split(":", 1)[1])
    await state.update_data(group_id=group_id)
    await query.message.answer(
        "Если хочешь, добавь комментарий к расходу. Отправь текст или /skip для пропуска."
    )
    await state.set_state(ExpenseStates.waiting_comment)


@router.callback_query(Text("new_category"), ExpenseStates.waiting_category)
async def expense_new_category(query: CallbackQuery, state: FSMContext) -> None:
    await query.answer()
    await query.message.answer(
        "Чтобы добавить новую категорию, воспользуйся разделом ⚙️ Категории."
    )
    await state.set_state(ExpenseStates.waiting_category)


@router.callback_query(Text("cancel"))
async def expense_cancel(query: CallbackQuery, state: FSMContext) -> None:
    await query.answer("Операция отменена.")
    await state.clear()
    await query.message.answer("Вернулся в главное меню.", reply_markup=main_menu_keyboard())


@router.message(ExpenseStates.waiting_comment)
async def expense_comment(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    amount = data.get("amount")
    category_id = data.get("category_id")
    group_id = data.get("group_id")
    if message.text == "/skip":
        comment = None
    else:
        comment = message.text

    async with AsyncSessionLocal() as session:
        user = await crud.get_user_by_telegram_id(session, message.from_user.id)
        if user is None or amount is None or category_id is None:
            await message.answer("Не удалось создать расход. Попробуй снова.")
            await state.clear()
            return
        await crud.add_expense(
            session,
            amount=amount,
            category_id=category_id,
            user_id=user.id,
            group_id=group_id,
            comment=comment,
        )
    await message.answer("Расход сохранен.", reply_markup=main_menu_keyboard())
    await state.clear()
