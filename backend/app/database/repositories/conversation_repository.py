"""Repository for conversation and message persistence."""

from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.conversation import Conversation, Message


class ConversationRepository:
    """Encapsulates SQLAlchemy queries for Conversation and Message."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def create_conversation(self, title: str = "New Conversation") -> Conversation:
        convo = Conversation(title=title.strip() or "New Conversation")
        self._db.add(convo)
        self._db.commit()
        self._db.refresh(convo)
        return convo

    def list_conversations(self) -> list[Conversation]:
        stmt = select(Conversation).order_by(Conversation.updated_at.desc())
        return list(self._db.scalars(stmt).all())

    def get_conversation(self, conversation_id: str) -> Conversation | None:
        stmt = (
            select(Conversation)
            .options(selectinload(Conversation.messages))
            .where(Conversation.id == conversation_id)
        )
        return self._db.scalar(stmt)

    def add_message(
        self,
        conversation: Conversation,
        role: str,
        content: str,
        sources_json: str | None = None,
        answer_mode: str | None = None,
    ) -> Message:
        msg = Message(
            conversation_id=conversation.id,
            role=role,
            content=content,
            sources_json=sources_json,
            answer_mode=answer_mode,
        )
        conversation.updated_at = datetime.now(timezone.utc)
        self._db.add(msg)
        self._db.add(conversation)
        self._db.commit()
        self._db.refresh(msg)
        return msg

    def update_title(self, conversation: Conversation, title: str) -> Conversation:
        conversation.title = title[:200]
        conversation.updated_at = datetime.now(timezone.utc)
        self._db.add(conversation)
        self._db.commit()
        self._db.refresh(conversation)
        return conversation

    def delete_conversation(self, conversation: Conversation) -> None:
        self._db.delete(conversation)
        self._db.commit()

