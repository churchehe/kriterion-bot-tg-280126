# File: tests/test_handlers.py
import pytest
from aiogram.types import Message, User
from handlers.commands import cmd_start
from database import create_user  # Mock if needed

@pytest.mark.asyncio
async def test_cmd_start_new_user():
    message = Message(text="/start", from_user=User(id=123, is_bot=False, first_name="Test"))
    state = None  # Mock FSMContext
    # Await cmd_start(message, state)
    # Assert responses
    pass

# Add more tests for other handlers, database interactions, etc.
