# BFB Telegram Expense Bot

Production-ready Telegram bot for tracking personal and shared expenses.

## Стек
- Python 3.11+
- aiogram
- PostgreSQL
- SQLAlchemy (async)
- Docker
- CapRover

## Переменные окружения
- `BOT_TOKEN` — токен Telegram-бота
- `DATABASE_URL` — URL подключения к PostgreSQL

Пример:
```
BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
DATABASE_URL=postgresql+asyncpg://postgres:postgres@postgres:5432/bfb_expenses
```

## Локальный запуск

1. Соберите контейнеры:
```powershell
docker-compose up --build
```

2. Бот будет доступен, когда контейнер запустится.

## CapRover деплой

1. Разместите проект в репозитории или загрузите архив на CapRover.
2. В `captain-definition` укажите `BOT_TOKEN` и `DATABASE_URL`.
3. Убедитесь, что `DATABASE_URL` указывает на внешний PostgreSQL.

Пример `DATABASE_URL` для CapRover:
```
postgresql+asyncpg://user:password@host:5432/dbname
```

## Структура данных
- `users` — пользователи Telegram
- `categories` — категории расходов
- `expenses` — записи расходов
- `groups` — группы пользователей
- `group_members` — участники групп

## Особенности
- Личный и групповой учет расходов
- Добавление новых категорий
- Быстрые категории через кнопки
- Недельные и месячные отчеты
- Асинхронный код и логирование
