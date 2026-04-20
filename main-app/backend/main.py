from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import os, logging

# Import models so SQLAlchemy metadata is populated before create_all.
from backend.models import history, restaurant, review, user  # noqa: F401
from backend.api.routes_auth import router as auth_router
from backend.api.routes_chat import router as chat_router
from backend.api.routes_restaurants import router as restaurants_router
from backend.api.routes_reviews import router as reviews_router
from backend.db.base import Base
from backend.db.session import engine
from backend.db.seed import seed_initial_data

logger = logging.getLogger("foodstack")

app = FastAPI(title="FoodStack API", version="2.0.0")

# ── CORS ──────────────────────────────────────────────────────────────────────
# ALLOWED_ORIGINS env var lets you restrict origins in production.
# Defaults to "*" for development convenience (tunnel URLs are unknown at
# startup, so wildcard is necessary when tunnelling).
# Example restriction:  ALLOWED_ORIGINS=https://foodstack.yourdomain.com
_raw_origins = os.getenv("ALLOWED_ORIGINS", "*")
ALLOWED_ORIGINS = [o.strip() for o in _raw_origins.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ─────────────────────────────────────────────────────────────────────────────

# ── Rate-limit (simple in-process token bucket) ───────────────────────────────
# Protects the Gemini-backed /api/chat endpoint from abuse when the app is
# reachable from the internet via a tunnel.
import time
from collections import defaultdict
from fastapi import HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware

class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Sliding-window rate limiter per client IP.
    Defaults: 30 requests / 60 seconds on /api/chat.
    Override with env vars RATE_LIMIT_REQUESTS and RATE_LIMIT_WINDOW_SECONDS.
    Set RATE_LIMIT_ENABLED=false to disable entirely (e.g. pure LAN use).
    """
    def __init__(self, app, requests: int = 30, window: int = 60):
        super().__init__(app)
        self.requests = int(os.getenv("RATE_LIMIT_REQUESTS", requests))
        self.window   = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", window))
        self.enabled  = os.getenv("RATE_LIMIT_ENABLED", "true").lower() != "false"
        self._buckets: dict[str, list[float]] = defaultdict(list)

    async def dispatch(self, request: Request, call_next):
        if not self.enabled or not request.url.path.startswith("/api/chat"):
            return await call_next(request)

        # Prefer X-Forwarded-For (set by Cloudflare tunnel) over raw IP
        client_ip = (
            request.headers.get("x-forwarded-for", "").split(",")[0].strip()
            or (request.client.host if request.client else "unknown")
        )
        now = time.monotonic()
        bucket = self._buckets[client_ip]
        # Evict timestamps outside the current window
        self._buckets[client_ip] = [t for t in bucket if now - t < self.window]
        if len(self._buckets[client_ip]) >= self.requests:
            logger.warning("Rate limit hit for %s", client_ip)
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Too many requests. Max {self.requests} per {self.window}s.",
            )
        self._buckets[client_ip].append(now)
        return await call_next(request)

app.add_middleware(RateLimitMiddleware)
# ─────────────────────────────────────────────────────────────────────────────

app.include_router(auth_router, prefix="/api")
app.include_router(restaurants_router, prefix="/api")
app.include_router(reviews_router, prefix="/api")
app.include_router(chat_router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok", "mode": "free-stack"}


@app.get("/")
def root():
    return {"message": "FoodStack API running"}


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    seed_initial_data()
