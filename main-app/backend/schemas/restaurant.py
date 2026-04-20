from pydantic import BaseModel, Field


class RestaurantBase(BaseModel):
    name: str
    address: str | None = None
    latitude: float
    longitude: float
    cuisine: str | None = None
    price_level: int | None = Field(default=None, ge=0, le=4)
    rating: float | None = Field(default=None, ge=0, le=5)
    review_count: int | None = Field(default=None, ge=0)
    sentiment_score: float | None = Field(default=None, ge=-1, le=1)
    rank_score: float | None = Field(default=None, ge=0, le=1)
    source: str = "osm"


class RestaurantOut(RestaurantBase):
    id: int
    osm_id: str | None = None

    class Config:
        from_attributes = True
