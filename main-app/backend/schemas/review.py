from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    restaurant_id: int = Field(gt=0)
    rating: float | None = Field(default=None, ge=0, le=5)
    comment: str | None = Field(default=None, max_length=2000)


class ReviewOut(BaseModel):
    id: int
    restaurant_id: int
    user_id: int | None = None
    rating: float | None = None
    comment: str | None = None
    sentiment_score: float | None = None

    class Config:
        from_attributes = True
