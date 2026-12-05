
from fastapi import APIRouter
from pydantic import BaseModel

from backend.app.services.web_service import general_web_search

router = APIRouter(prefix="/web", tags=["Web Search"])


class WebSearchRequest(BaseModel):
    question: str


@router.post("/search")
def search_web(data: WebSearchRequest):
    return general_web_search(data.question)
