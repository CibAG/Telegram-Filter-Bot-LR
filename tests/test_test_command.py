from __future__ import annotations

from aiogram.types import Chat as TgChat
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import repo
from app.handlers import private

CHAT_ID = -1005550002222


class FakeMessage:
    def __init__(self, text: str) -> None:
        self.text = text
        self.answers: list[str] = []

    async def answer(self, text: str, **kwargs: object) -> None:
        self.answers.append(text)


async def _prepare(session: AsyncSession) -> None:
    await repo.upsert_chat(
        session,
        TgChat(id=CHAT_ID, type="supergroup", title="LR Club", is_forum=True),
    )
    await repo.add_word_filter(
        session,
        chat_id=CHAT_ID,
        thread_id=None,
        pattern="сусолка",
        match_type="word",
        case_sensitive=False,
        created_by=1,
    )


async def test_test_command_reports_word_match(session: AsyncSession) -> None:
    await _prepare(session)
    message = FakeMessage("/test сусолка")

    await private.cmd_test(message, session)  # type: ignore[arg-type]

    assert len(message.answers) == 1
    assert "✅" in message.answers[0]
    assert "сусолка" in message.answers[0]
    assert "LR Club" in message.answers[0]


async def test_test_command_reports_no_match(session: AsyncSession) -> None:
    await _prepare(session)
    message = FakeMessage("/test обычный текст без запретов")

    await private.cmd_test(message, session)  # type: ignore[arg-type]

    assert "❌" in message.answers[0]


async def test_test_command_without_text_shows_usage(session: AsyncSession) -> None:
    message = FakeMessage("/test")

    await private.cmd_test(message, session)  # type: ignore[arg-type]

    assert "Использование" in message.answers[0]
