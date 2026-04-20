from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.api.deps import get_current_user, get_db, get_optional_user
from backend.models.restaurant import Restaurant
from backend.models.review import RestaurantReview
from backend.models.user import User
from backend.schemas.review import ReviewCreate, ReviewOut
from backend.services.sentiment import estimate_sentiment

router = APIRouter(prefix="/reviews", tags=["reviews"])


@router.post("", response_model=ReviewOut)
def create_review(
    payload: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    restaurant = db.get(Restaurant, payload.restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")

    review = RestaurantReview(
        restaurant_id=payload.restaurant_id,
        user_id=current_user.id if current_user else None,
        rating=payload.rating,
        comment=payload.comment,
        sentiment_score=estimate_sentiment(payload.comment or ""),
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return review


@router.get("", response_model=list[ReviewOut])
def list_reviews(
    restaurant_id: int | None = None,
    db: Session = Depends(get_db),
):
    stmt = db.query(RestaurantReview).order_by(RestaurantReview.created_at.desc())
    if restaurant_id is not None:
        stmt = stmt.filter(RestaurantReview.restaurant_id == restaurant_id)
    return stmt.limit(100).all()
