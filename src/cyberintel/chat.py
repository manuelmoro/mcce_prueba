"""Chat style interface for interacting with actor intelligence."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from .datalake import DataLake
from .models import ChatSession


class ChatService:
    """Simple chat log manager for analyst interactions."""

    def __init__(self, datalake: DataLake) -> None:
        self.datalake = datalake

    def create_session(self, session_id: str, actor_id: Optional[str]) -> ChatSession:
        session = ChatSession(session_id=session_id, actor_id=actor_id)
        self.datalake.upsert_chat(session)
        return session

    def post_message(self, session_id: str, author: str, content: str) -> ChatSession:
        session = self.datalake.get_chat(session_id)
        if not session:
            session = self.create_session(session_id, actor_id=None)
        session.add_message(author=author, content=content, timestamp=datetime.utcnow())
        self.datalake.upsert_chat(session)
        return session
