
from backend.app.models.user import Base
from backend.app.models.chat import ChatSession, ChatMessage
from backend.app.database.connection import engine

Base.metadata.create_all(
    bind=engine,
    tables=[
        ChatSession.__table__,
        ChatMessage.__table__
    ],
    checkfirst=True
)

print("Chat history tables created successfully!")
