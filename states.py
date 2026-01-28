# File: states.py
from aiogram.fsm.state import StatesGroup, State

class MainFlow(StatesGroup):
    searching_studio = State()
    selecting_studio = State()
    rating_criterion = State()
    verification = State()
