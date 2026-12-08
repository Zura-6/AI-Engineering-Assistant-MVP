"""Conversation history and chat orchestration service."""

import json

from app.database.repositories.conversation_repository import ConversationRepository
from app.models.conversation import Conversation, Message
from app.schemas.chat import AnswerMode, MessageResponse
from app.schemas.search import RetrievalMode, SourceCitation
from app.services.rag_service import RAGService


class ConversationNotFoundError(Exception):
    """Raised when a conversation ID does not exist."""


class ConversationService:
    """Manages conversations, message persistence, and RAG-backed chat turns."""

    def __init__(
        self,
        repo: ConversationRepository,
        rag_service: RAGService | None = None,
    ) -> None:
        self._repo = repo
        self._rag = rag_service

    @staticmethod
    def serialize_message(msg: Message) -> MessageResponse:
        """Convert ORM Message into API MessageResponse."""
        sources: list[SourceCitation] = []
        if msg.sources_json:
            try:
                raw = json.loads(msg.sources_json)
                sources = [SourceCitation(**item) for item in raw]
            except (json.JSONDecodeError, TypeError):
                sources = []

        mode: AnswerMode | None = None
        if msg.answer_mode in ("rag", "general", "insufficient_evidence"):
            mode = msg.answer_mode  # type: ignore[assignment]

        return MessageResponse(
            id=msg.id,
            conversation_id=msg.conversation_id,
            role=msg.role,
            content=msg.content,
            sources=sources,
            answer_mode=mode,
            created_at=msg.created_at,
        )

    def create_conversation(self, title: str = "New Conversation") -> Conversation:
        return self._repo.create_conversation(title=title)

    def list_conversations(self) -> list[Conversation]:
        return self._repo.list_conversations()

    def get_conversation(self, conversation_id: str) -> Conversation:
        convo = self._repo.get_conversation(conversation_id)
        if convo is None:
            raise ConversationNotFoundError(
                f"Conversation '{conversation_id}' not found."
            )
        return convo

    def delete_conversation(self, conversation_id: str) -> None:
        convo = self.get_conversation(conversation_id)
        self._repo.delete_conversation(convo)

    async def send_message(
        self,
        user_text: str,
        conversation_id: str | None = None,
        use_rag: bool = True,
        strict_rag: bool = False,
        top_k: int = 5,
        retrieval_mode: RetrievalMode = "hybrid",
    ) -> tuple[Conversation, Message, Message]:
        """Persist user message, run RAG/LLM, and persist assistant response."""
        if self._rag is None:
            raise RuntimeError("RAGService is required to send chat messages.")

        if conversation_id:
            convo = self.get_conversation(conversation_id)
        else:
            auto_title = user_text.strip()[:60] or "New Conversation"
            convo = self._repo.create_conversation(title=auto_title)

        history = [
            {"role": m.role, "content": m.content}
            for m in convo.messages
            if m.role in ("user", "assistant")
        ]

        if convo.title == "New Conversation" and not history:
            self._repo.update_title(convo, user_text.strip()[:60])

        user_msg = self._repo.add_message(
            conversation=convo,
            role="user",
            content=user_text,
        )

        rag_result = await self._rag.answer_question(
            question=user_text,
            history=history,
            use_rag=use_rag,
            strict_rag=strict_rag,
            top_k=top_k,
            retrieval_mode=retrieval_mode,
        )

        sources_json = (
            json.dumps([s.model_dump() for s in rag_result.sources])
            if rag_result.sources
            else None
        )
        assistant_msg = self._repo.add_message(
            conversation=convo,
            role="assistant",
            content=rag_result.answer,
            sources_json=sources_json,
            answer_mode=rag_result.answer_mode,
        )
        return convo, user_msg, assistant_msg

