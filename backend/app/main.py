from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from collections import defaultdict
import time

from app.core.config import settings
from app.db.session import engine, Base
from app.api.v1.router import api_router
from app import models  # noqa

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, limit_per_minute: int):
        super().__init__(app)
        self.limit = limit_per_minute
        self.hits = defaultdict(list)

    async def dispatch(self, request: Request, call_next):
        ip = request.client.host if request.client else "unknown"
        now = time.time()
        window = [t for t in self.hits[ip] if now - t < 60]
        window.append(now)
        self.hits[ip] = window
        if len(window) > self.limit:
            return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded"})
        return await call_next(request)

def create_app() -> FastAPI:
    app = FastAPI(title=settings.APP_NAME, version="1.0.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RateLimitMiddleware, limit_per_minute=settings.RATE_LIMIT_PER_MINUTE)

    @app.get("/health")
    def health():
        return {"status": "ok", "service": settings.APP_NAME}

    app.include_router(api_router, prefix="/api/v1")
    return app

app = create_app()

# Create tables for simple dev startup (Alembic also provided)
Base.metadata.create_all(bind=engine)
