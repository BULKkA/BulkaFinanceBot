from aiogram import Dispatcher

from app.bot.handlers.category import router as category_router
from app.bot.handlers.expense import router as expense_router
from app.bot.handlers.group import router as group_router
from app.bot.handlers.report import router as report_router
from app.bot.handlers.start import router as start_router


def register_routers(dp: Dispatcher) -> None:
    dp.include_router(start_router)
    dp.include_router(expense_router)
    dp.include_router(category_router)
    dp.include_router(group_router)
    dp.include_router(report_router)
