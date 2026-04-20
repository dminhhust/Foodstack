from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    user_latitude: float | None = None
    user_longitude: float | None = None
    max_distance_km: float | None = Field(default=10.0, ge=0.1)


class ChatResponse(BaseModel):
    answer: str
    restaurants: list[dict] = []
