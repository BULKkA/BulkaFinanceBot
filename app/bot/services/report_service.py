from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Tuple

from aiogram import Bot
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.db import crud
from app.bot.db.models import Group, User


def get_week_range(reference: datetime) -> Tuple[datetime, datetime]:
    start = reference - timedelta(days=reference.weekday())
    end = start + timedelta(days=7)
    return datetime(start.year, start.month, start.day), datetime(end.year, end.month, end.day)


def get_month_range(reference: datetime) -> Tuple[datetime, datetime]:
    start = datetime(reference.year, reference.month, 1)
    if reference.month == 12:
        end = datetime(reference.year + 1, 1, 1)
    else:
        end = datetime(reference.year, reference.month + 1, 1)
    return start, end


def format_report(total: Decimal, breakdown: List[Tuple[str, Decimal]], title: str) -> str:
    lines = [f"{title}", f"Общая сумма: {total:.2f} ₽"]
    if breakdown:
        lines.append("Разбивка по категориям:")
        for category, amount in breakdown:
            lines.append(f"- {category}: {amount:.2f} ₽")
    else:
        lines.append("Нет расходов за выбранный период.")
    return "\n".join(lines)


async def send_weekly_reports(bot: Bot, session: AsyncSession) -> None:
    now = datetime.utcnow()
    start, end = get_week_range(now - timedelta(days=1))

    users = await session.execute(select(User))
    for user in users.scalars().all():
        total, breakdown = await crud.get_expense_summary(session, user.id, start, end)
        text = format_report(total, breakdown, "Еженедельный личный отчет")
        await bot.send_message(user.telegram_id, text)

        groups = await crud.get_user_groups(session, user.id)
        for group in groups:
            total, breakdown = await crud.get_group_expense_summary(session, group.id, start, end)
            text = format_report(total, breakdown, f"Еженедельный отчет по группе {group.name}")
            await bot.send_message(user.telegram_id, text)
