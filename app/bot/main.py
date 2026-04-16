import asyncio
import logging
from datetime import datetime, timedelta

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from app.bot.config import settings
from app.bot.db import crud
from app.bot.db.base import Base
from app.bot.db.session import AsyncSessionLocal, engine
from app.bot.handlers import register_routers
from app.bot.services.report_service import send_weekly_reports

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


async def init_database() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncSessionLocal() as session:
        await crud.ensure_default_categories(session)


async def weekly_report_scheduler(bot: Bot) -> None:
    while True:
        now = datetime.utcnow()
        days_until_monday = (7 - now.weekday()) % 7
        next_monday = datetime(
            now.year,
            now.month,
            now.day,
            9,
        ) + timedelta(days=days_until_monday)
        if next_monday <= now:
            next_monday += timedelta(days=7)
        wait_seconds = (next_monday - now).total_seconds()
        logger.info("Next weekly report in %.0f seconds", wait_seconds)
        await asyncio.sleep(wait_seconds)
        async with AsyncSessionLocal() as session:
            await send_weekly_reports(bot, session)


async def main() -> None:
    bot = Bot(token=settings.bot_token, parse_mode="HTML")
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    register_routers(dp)

    await init_database()
    asyncio.create_task(weekly_report_scheduler(bot))

    logger.info("Bot started")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
