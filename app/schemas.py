from pydantic import BaseModel, Field


class ResumeAnalysis(BaseModel):

    candidate_name: str | None = None

    score: int = Field(ge=0, le=100)

    matched_skills: list[str] = Field(default_factory=list)

    missing_skills: list[str] = Field(default_factory=list)

    reasoning: str