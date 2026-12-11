from pydantic import BaseModel, Field


class Source(BaseModel):
    text: str
    metadata: dict = Field(default_factory=dict)
    score: float = 0.0


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    history: list[dict[str, str]] = Field(default_factory=list)


class AskResponse(BaseModel):
    answer: str
    sources: list[Source]


class IngestRequest(BaseModel):
    text: str = Field(min_length=1)
    title: str = "Untitled"


class HealthResponse(BaseModel):
    status: str
    asr: str
    llm: str
    tts: str
