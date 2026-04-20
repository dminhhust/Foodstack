from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.api.deps import get_db, get_optional_user
from backend.models.history import ChatHistory
from backend.models.user import User
from backend.schemas.chat import ChatRequest, ChatResponse
from backend.services.gemini import GeminiClient
from backend.services.rag import build_context, fetch_relevant_restaurants
from backend.services.recommendation import recommend_restaurants

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(
    payload: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    retrieved = fetch_relevant_restaurants(
        db=db,
        query=payload.message,
        user_latitude=payload.user_latitude,
        user_longitude=payload.user_longitude,
        max_distance_km=payload.max_distance_km,
        limit=8,
    )
    context = build_context(retrieved)

    recommendations = recommend_restaurants(
        db=db,
        query=payload.message,
        user_latitude=payload.user_latitude,
        user_longitude=payload.user_longitude,
        max_distance_km=payload.max_distance_km,
        limit=5,
    )

    assistant = GeminiClient()
    answer = assistant.generate(prompt=payload.message, context=context)

    if current_user is not None:
        history = ChatHistory(
            user_id=current_user.id,
            user_message=payload.message,
            assistant_message=answer,
        )
        db.add(history)
        db.commit()

    return ChatResponse(answer=answer, restaurants=recommendations)
