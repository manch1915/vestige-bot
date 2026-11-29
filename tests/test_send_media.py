"""Re-sending saved media when Telegram refuses the original file_id."""

from __future__ import annotations

import io
from typing import Any

from aiogram.types import BufferedInputFile, File

from vestige.media import send_media


class RefusingBot:
    """A bot double that refuses some uploads the way Telegram does.

    ``refuse`` lists the send methods that fail; ``refuse_file_id`` makes them
    fail only when called with a bare file_id string.
    """

    def __init__(self, refuse: set[str], *, refuse_file_id_only: bool = False) -> None:
        self.refuse = refuse
        self.refuse_file_id_only = refuse_file_id_only
        self.calls: list[tuple[str, Any]] = []

        for name in (
            "send_photo",
            "send_video",
            "send_animation",
            "send_video_note",
            "send_voice",
            "send_audio",
            "send_document",
            "send_sticker",
        ):
            setattr(self, name, self._sender(name))

    def _sender(self, name: str):
        async def send(chat_id: int, payload: Any, **kwargs: Any) -> str:
            self.calls.append((name, payload))
            refused = name in self.refuse and (
                not self.refuse_file_id_only or isinstance(payload, str)
            )
            if refused:
                raise RuntimeError(f"{name} refused")
            return f"sent by {name}"

        return send

    async def get_file(self, file_id: str) -> File:
        return File(file_id=file_id, file_unique_id="u-1", file_path="video_notes/file_7.mp4")

    async def download_file(self, file_path: str) -> io.BytesIO:
        return io.BytesIO(b"mp4 bytes")


async def test_view_once_file_is_downloaded_when_file_id_is_refused() -> None:
    bot = RefusingBot({"send_video_note"}, refuse_file_id_only=True)

    sent = await send_media(
        bot,  # type: ignore[arg-type]
        42,
        kind="video_note",
        file_id="once-id",
        file_path=None,
    )

    assert sent == "sent by send_video_note"
    name, payload = bot.calls[-1]
    assert name == "send_video_note"
    assert isinstance(payload, BufferedInputFile)
    assert payload.data == b"mp4 bytes"
    assert payload.filename == "file_7.mp4"


async def test_falls_back_to_document_when_the_owner_blocks_video_notes() -> None:
    bot = RefusingBot({"send_video_note"})

    sent = await send_media(
        bot,  # type: ignore[arg-type]
        42,
        kind="video_note",
        file_id="once-id",
        file_path=None,
        caption="card",
    )

    assert sent == "sent by send_document"
    name, payload = bot.calls[-1]
    assert isinstance(payload, BufferedInputFile)
    assert name == "send_document"


async def test_file_id_is_used_when_telegram_accepts_it() -> None:
    bot = RefusingBot(set())

    sent = await send_media(
        bot,  # type: ignore[arg-type]
        42,
        kind="photo",
        file_id="photo-id",
        file_path=None,
    )

    assert sent == "sent by send_photo"
    assert bot.calls == [("send_photo", "photo-id")]
