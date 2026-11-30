"""The settings screen and the view-once switches it no longer shows."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from aiogram.types import Chat, Message, PhotoSize, User

from vestige.handlers.business import _maybe_rescue_one_time
from vestige.handlers.settings import settings_keyboard
from vestige.storage import Connection, Prefs, Storage

NOW = datetime.now(tz=timezone.utc)


def callbacks(prefs: Prefs) -> list[str]:
    return [row[0].callback_data or "" for row in settings_keyboard(prefs).inline_keyboard]


def test_settings_hide_view_once_switches() -> None:
    data = callbacks(Prefs(owner_id=42))

    assert "pref:capture_once" not in data
    assert "pref:capture_any_media" not in data
    assert data == ["pref:notify_deleted", "pref:notify_edited", "pref:include_own", "pref:lang"]


class RecordingBot:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def __getattr__(self, name: str) -> Any:
        async def call(*args: Any, **kwargs: Any) -> str:
            self.calls.append(name)
            return name

        return call


async def test_any_media_preference_no_longer_triggers_a_card(
    storage: Storage, connection: Connection
) -> None:
    await storage.toggle_pref(connection.owner_id, "capture_any_media")
    assert (await storage.get_prefs(connection.owner_id)).capture_any_media is True

    chat = Chat(id=100, type="private", first_name="Полина")
    original = Message(
        message_id=1,
        date=NOW,
        chat=chat,
        from_user=User(id=7, is_bot=False, first_name="Полина"),
        photo=[PhotoSize(file_id="p", file_unique_id="u-p", width=90, height=90)],
    )
    reply = Message(
        message_id=2,
        date=NOW,
        chat=chat,
        from_user=User(id=connection.owner_id, is_bot=False, first_name="Owner"),
        text="ок",
        reply_to_message=original,
    )
    bot = RecordingBot()

    await _maybe_rescue_one_time(reply, bot, storage, connection)  # type: ignore[arg-type]

    assert bot.calls == []
