from aiogram.fsm.state import StatesGroup, State


class ExpenseStates(StatesGroup):
    waiting_amount = State()
    waiting_category = State()
    waiting_group = State()
    waiting_comment = State()


class CategoryStates(StatesGroup):
    waiting_name = State()


class GroupStates(StatesGroup):
    waiting_name = State()
    waiting_member = State()


class ReportStates(StatesGroup):
    waiting_group = State()
