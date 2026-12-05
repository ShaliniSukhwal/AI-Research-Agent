
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field, field_validator

from backend.app.core.dependencies import get_current_user
from backend.app.services.research_graph import run_research_graph

router = APIRouter(prefix="/research", tags=["Research"])


class ResearchRequest(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=2000
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:
        value = value.strip()

        if len(value) < 3:
            raise ValueError("Question must contain at least 3 characters")

        return value


@router.post("/ask", dependencies=[Depends(get_current_user)])
def ask_research(data: ResearchRequest):
    return run_research_graph(data.question)