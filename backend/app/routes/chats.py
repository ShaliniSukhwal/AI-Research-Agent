
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.core.dependencies import get_db, get_current_user
from backend.app.models.user import User
from backend.app.models.chat import ChatSession, ChatMessage

router = APIRouter(prefix="/chats", tags=["Chat History"])


def owned_chat(db: Session, user_id: int, chat_id: int):
    chat = db.query(ChatSession).filter(
        ChatSession.id == chat_id,
        ChatSession.user_id == user_id
    ).first()

    if chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")

    return chat


def chat_data(chat):
    return {
        "id": chat.id,
        "title": chat.title,
        "created_at": chat.created_at
    }


def message_data(message):
    return {
        "id": message.id,
        "chat_id": message.chat_id,
        "role": message.role,
        "content": message.content,
        "source": message.source,
        "sources": message.sources or [],
        "created_at": message.created_at
    }


class CreateChatRequest(BaseModel):
    title: str = Field(default="New Chat", min_length=1, max_length=200)


class UpdateChatRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class ChatMessageRequest(BaseModel):
    role: str
    content: str = Field(min_length=1)
    source: str | None = Field(default=None, max_length=20)
    sources: list[Any] = Field(default_factory=list, max_length=20)


@router.get("")
def get_my_chats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    chats = db.query(ChatSession).filter(
        ChatSession.user_id == current_user.id
    ).order_by(
        ChatSession.created_at.desc(),
        ChatSession.id.desc()
    ).all()

    updated = False

    for chat in chats:
        if chat.title == "New Chat":
            first = db.query(ChatMessage).filter(
                ChatMessage.chat_id == chat.id,
                ChatMessage.role == "user"
            ).order_by(ChatMessage.id.asc()).first()

            if first:
                chat.title = first.content.strip()[:60] or "New Chat"
                updated = True

    if updated:
        db.commit()

    return {
        "total_chats": len(chats),
        "chats": [chat_data(chat) for chat in chats]
    }


@router.post("", status_code=201)
def create_chat(
    data: CreateChatRequest = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    title = (data.title if data else "New Chat").strip()

    if not title:
        raise HTTPException(
            status_code=422,
            detail="Title cannot be empty"
        )

    chat = ChatSession(
        user_id=current_user.id,
        title=title
    )

    db.add(chat)
    db.commit()
    db.refresh(chat)

    return chat_data(chat)


@router.patch("/{chat_id}")
def update_chat(
    chat_id: int,
    data: UpdateChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    chat = owned_chat(db, current_user.id, chat_id)
    title = data.title.strip()

    if not title:
        raise HTTPException(
            status_code=422,
            detail="Title cannot be empty"
        )

    chat.title = title
    db.commit()
    db.refresh(chat)

    return chat_data(chat)


@router.post("/{chat_id}/messages", status_code=201)
def save_chat_message(
    chat_id: int,
    data: ChatMessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    chat = owned_chat(db, current_user.id, chat_id)

    if data.role not in ("user", "assistant"):
        raise HTTPException(
            status_code=422,
            detail="Invalid message role"
        )

    if data.role == "user" and (data.source or data.sources):
        raise HTTPException(
            status_code=422,
            detail="User messages cannot have research sources"
        )

    if data.source not in (None, "document", "web", "none", "mcp"):
        raise HTTPException(
            status_code=422,
            detail="Invalid research source"
        )

    message = ChatMessage(
        chat_id=chat.id,
        role=data.role,
        content=data.content,
        source=data.source if data.role == "assistant" else None,
        sources=data.sources if data.role == "assistant" else []
    )

    db.add(message)

    if data.role == "user" and chat.title == "New Chat":
        chat.title = data.content.strip()[:60] or "New Chat"

    db.commit()
    db.refresh(message)

    return message_data(message)


@router.get("/{chat_id}/messages")
def get_chat_messages(
    chat_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    owned_chat(db, current_user.id, chat_id)

    messages = db.query(ChatMessage).filter(
        ChatMessage.chat_id == chat_id
    ).order_by(ChatMessage.id.asc()).all()

    return {
        "chat_id": chat_id,
        "total_messages": len(messages),
        "messages": [message_data(m) for m in messages]
    }


@router.delete("/{chat_id}")
def delete_chat(
    chat_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    chat = owned_chat(db, current_user.id, chat_id)

    db.query(ChatMessage).filter(
        ChatMessage.chat_id == chat_id
    ).delete()

    db.delete(chat)
    db.commit()

    return {
        "message": "Chat deleted successfully",
        "chat_id": chat_id
    }
