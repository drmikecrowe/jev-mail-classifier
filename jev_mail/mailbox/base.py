from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

# Jev rejects input over its token limit (measured between 28k and 38k tokens,
# GH-2 decisions.md fact 11) with max_tokens_exceeded, failing the whole run.
MAX_STATE_BODY_CHARS = 20_000


@dataclass
class Email:
    uid: int | str
    subject: str
    body: str
    message_id: str = ""
    sender: str = ""
    list_unsubscribe: str = ""
    list_unsubscribe_post: str = ""

    @property
    def state(self) -> str:
        return f"Subject: {self.subject}\n\n{self.body[:MAX_STATE_BODY_CHARS]}"


class MailBackend(Protocol):
    """What the run pipeline needs from a mail backend. IDLE stays on the
    IMAP `Mailbox` only, because `watch` is IMAP-specific."""

    def fetch_unprocessed(self, limit: int | None = None) -> list[Email]: ...

    def fetch_senders(self, limit: int | None = None) -> list[tuple[str, str]]: ...

    def folder_mail(self, folder: str, marker: str) -> list[tuple[int | str, str, bool]]: ...

    def folder_unread(self, folder: str, min_unread: int) -> list[tuple[int | str, str, bool]]: ...

    def add_label(self, folder: str, uid: int | str, marker: str) -> None: ...

    def trash(self, folder: str, uids: list[int | str]) -> None: ...

    def labeled_mail(self, marker: str) -> list[Email]: ...

    def relabel(self, uid: int | str, old: str, new: str) -> None: ...

    def mark_processed(self, uid: int | str) -> None: ...

    def add_tag(self, uid: int | str, value: str) -> None: ...

    def move(self, uid: int | str, folder: str) -> None: ...

    def set_flag(self, uid: int | str, flagged: bool) -> None: ...

    def set_seen(self, uid: int | str, seen: bool) -> None: ...
