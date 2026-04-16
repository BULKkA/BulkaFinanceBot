from datetime import datetime
from decimal import Decimal
from typing import List, Optional, Tuple

from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.db.models import Category, Expense, Group, GroupMember, User

DEFAULT_CATEGORIES = [
    "Продукты",
    "Транспорт",
    "Развлечения",
    "Жилье",
    "Коммунальные",
    "Здоровье",
    "Образование",
    "Одежда",
]


async def get_or_create_user(
    session: AsyncSession,
    telegram_id: int,
    username: Optional[str],
    first_name: Optional[str],
    last_name: Optional[str],
) -> User:
    stmt = select(User).where(User.telegram_id == telegram_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    if user:
        return user

    user = User(
        telegram_id=telegram_id,
        username=username,
        first_name=first_name,
        last_name=last_name,
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def ensure_default_categories(session: AsyncSession) -> None:
    stmt = select(Category).where(Category.is_default.is_(True))
    result = await session.execute(stmt)
    existing = {c.name for c in result.scalars().all()}
    for name in DEFAULT_CATEGORIES:
        if name not in existing:
            category = Category(name=name, is_default=True)
            session.add(category)
    await session.commit()


async def list_categories(session: AsyncSession, user_id: int) -> List[Category]:
    stmt = select(Category).where(
        or_(Category.is_default.is_(True), Category.owner_id == user_id)
    ).order_by(Category.name)
    result = await session.execute(stmt)
    return result.scalars().all()


async def create_category(session: AsyncSession, name: str, owner_id: int) -> Category:
    category = Category(name=name, owner_id=owner_id, is_default=False)
    session.add(category)
    await session.commit()
    await session.refresh(category)
    return category


async def create_group(session: AsyncSession, name: str, owner_id: int) -> Group:
    group = Group(name=name, owner_id=owner_id)
    session.add(group)
    await session.commit()
    await session.refresh(group)
    membership = GroupMember(group_id=group.id, user_id=owner_id)
    session.add(membership)
    await session.commit()
    return group


async def get_user_groups(session: AsyncSession, user_id: int) -> List[Group]:
    stmt = (
        select(Group)
        .join(GroupMember)
        .where(GroupMember.user_id == user_id)
        .order_by(Group.name)
    )
    result = await session.execute(stmt)
    return result.scalars().all()


async def get_group_by_name(session: AsyncSession, name: str) -> Optional[Group]:
    stmt = select(Group).where(Group.name == name)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def get_group_by_id(session: AsyncSession, group_id: int) -> Optional[Group]:
    stmt = select(Group).where(Group.id == group_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def get_user_by_telegram_id(session: AsyncSession, telegram_id: int) -> Optional[User]:
    stmt = select(User).where(User.telegram_id == telegram_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def get_user_by_username(session: AsyncSession, username: str) -> Optional[User]:
    stmt = select(User).where(User.username == username)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def add_user_to_group(session: AsyncSession, group: Group, user: User) -> GroupMember:
    stmt = select(GroupMember).where(
        GroupMember.group_id == group.id,
        GroupMember.user_id == user.id,
    )
    result = await session.execute(stmt)
    existing = result.scalar_one_or_none()
    if existing:
        return existing

    member = GroupMember(group_id=group.id, user_id=user.id)
    session.add(member)
    await session.commit()
    await session.refresh(member)
    return member


async def add_expense(
    session: AsyncSession,
    amount: Decimal,
    category_id: int,
    user_id: int,
    group_id: Optional[int] = None,
    comment: Optional[str] = None,
) -> Expense:
    expense = Expense(
        amount=amount,
        category_id=category_id,
        user_id=user_id,
        group_id=group_id,
        comment=comment,
    )
    session.add(expense)
    await session.commit()
    await session.refresh(expense)
    return expense


async def get_expense_summary(
    session: AsyncSession,
    user_id: int,
    start_date: datetime,
    end_date: datetime,
) -> Tuple[Decimal, List[Tuple[str, Decimal]]]:
    total_stmt = (
        select(func.coalesce(func.sum(Expense.amount), 0))
        .where(
            Expense.user_id == user_id,
            Expense.group_id.is_(None),
            Expense.created_at >= start_date,
            Expense.created_at < end_date,
        )
    )
    categories_stmt = (
        select(Category.name, func.coalesce(func.sum(Expense.amount), 0).label("total"))
        .join(Category, Category.id == Expense.category_id)
        .where(
            Expense.user_id == user_id,
            Expense.group_id.is_(None),
            Expense.created_at >= start_date,
            Expense.created_at < end_date,
        )
        .group_by(Category.name)
        .order_by(func.sum(Expense.amount).desc())
    )
    total_result = await session.execute(total_stmt)
    total = total_result.scalar_one()
    categories_result = await session.execute(categories_stmt)
    categories = categories_result.all()
    return total, categories


async def get_group_expense_summary(
    session: AsyncSession,
    group_id: int,
    start_date: datetime,
    end_date: datetime,
) -> Tuple[Decimal, List[Tuple[str, Decimal]]]:
    total_stmt = (
        select(func.coalesce(func.sum(Expense.amount), 0))
        .where(
            Expense.group_id == group_id,
            Expense.created_at >= start_date,
            Expense.created_at < end_date,
        )
    )
    categories_stmt = (
        select(Category.name, func.coalesce(func.sum(Expense.amount), 0).label("total"))
        .join(Category, Category.id == Expense.category_id)
        .where(
            Expense.group_id == group_id,
            Expense.created_at >= start_date,
            Expense.created_at < end_date,
        )
        .group_by(Category.name)
        .order_by(func.sum(Expense.amount).desc())
    )
    total_result = await session.execute(total_stmt)
    total = total_result.scalar_one()
    categories_result = await session.execute(categories_stmt)
    categories = categories_result.all()
    return total, categories
