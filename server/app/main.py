from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from server.app.config import settings
from server.app.db.session import init_db
from server.app.middleware.logging import RequestLoggingMiddleware
from server.app.middleware.error_handler import register_error_handlers
from server.app.api.health import router as health_router
from server.app.api.auth import router as auth_router
from server.app.api.documents import router as documents_router
from server.app.api.conversations import router as conversations_router
from server.app.api.chat import router as chat_router
from server.app.api.admin import router as admin_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: initialize database tables
    try:
        init_db()
        print("[Startup] CampusAI Database initialized successfully.")
    except Exception as e:
        print(f"[Startup Warning] Database initialization: {e}")
    yield

app = FastAPI(
    title=settings.APP_NAME,
    description="CampusAI - Production-Ready RAG College Information Assistant API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
origins = [
    settings.CLIENT_URL,
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID", "X-Process-Time-Ms"]
)

# Request logging & Error Handlers
app.add_middleware(RequestLoggingMiddleware)
register_error_handlers(app)

# Include API Routers under /api
app.include_router(health_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(documents_router, prefix="/api")
app.include_router(conversations_router, prefix="/api")
app.include_router(chat_router, prefix="/api")
app.include_router(admin_router, prefix="/api")

@app.get("/")
def root():
    return {
        "message": f"Welcome to {settings.APP_NAME} API",
        "docs": "/docs",
        "health": "/api/health"
    }
