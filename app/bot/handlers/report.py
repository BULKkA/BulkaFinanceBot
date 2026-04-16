from datetime import datetime
from typing import Optional

from aiogram import Router
from aiogram.filters import Command, Text
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.db import crud
from app.bot.db.session import AsyncSessionLocal
from app.bot.keyboards import inline
from app.bot.keyboards.reply import main_menu_keyboard
from app.bot.services.report_service import format_report, get_month_range, get_week_range
from app.bot.states.expense_states import ReportStates

router = Router()


@router.message(Command(commands=["week_report"]))
@router.message(Text(text="📊 Отчет за неделю"))
async def week_report_menu(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Выбери тип отчета:", reply_markup=inline.report_type_buttons())
    await state.update_data(period="week")
    await state.set_state(ReportStates.waiting_group)


@router.message(Command(commands=["month_report"]))
@router.message(Text(text="📈 Отчет за месяц"))
async def month_report_menu(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Выбери тип отчета:", reply_markup=inline.report_type_buttons())
    await state.update_data(period="month")
    await state.set_state(ReportStates.waiting_group)


@router.callback_query(Text(startswith="report:"), ReportStates.waiting_group)
async def select_report_type(query: CallbackQuery, state: FSMContext) -> None:
    await query.answer()
    report_type = query.data.split(":", 1)[1]
    await state.update_data(report_type=report_type)
    if report_type == "group":
        async with AsyncSessionLocal() as session:
            user = await crud.get_user_by_telegram_id(session, query.from_user.id)
            groups = await crud.get_user_groups(session, user.id) if user else []
        if not groups:
            await query.message.answer("У тебя нет групп для отчета.", reply_markup=main_menu_keyboard())
            await state.clear()
            return
        await query.message.answer("Выбери группу:", reply_markup=inline.group_buttons([(group.id, group.name) for group in groups]))
    else:
        await query.message.answer("Генерирую личный отчет...")
        await send_report(query.message, query.from_user.id, None, state)


@router.callback_query(Text(startswith="group:"), ReportStates.waiting_group)
async def choose_report_group(query: CallbackQuery, state: FSMContext) -> None:
    await query.answer()
    group_id = int(query.data.split(":", 1)[1])
    await state.update_data(group_id=group_id)
    await send_report(query.message, query.from_user.id, group_id, state)


async def send_report(message: Message, telegram_id: int, group_id: Optional[int], state: FSMContext) -> None:
    now = datetime.utcnow()
    data = await state.get_data()
    period = data.get("period", "week")
    if period == "month":
        start, end = get_month_range(now)
        title = "Месячный отчет"
    else:
        start, end = get_week_range(now)
        title = "Недельный отчет"

    async with AsyncSessionLocal() as session:
        if group_id is None:
            user = await crud.get_user_by_telegram_id(session, telegram_id)
            if user is None:
                await message.answer("Пользователь не найден.")
                await state.clear()
                return
            total, breakdown = await crud.get_expense_summary(session, user.id, start, end)
        else:
            total, breakdown = await crud.get_group_expense_summary(session, group_id, start, end)
    text = format_report(total, breakdown, title)
    await message.answer(text, reply_markup=main_menu_keyboard())
    await state.clear()
