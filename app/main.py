from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import settings
from app.routes.auth import router as auth_router
from app.routes.aadhaar import router as aadhaar_router
from app.routes.pan import router as pan_router
from app.api.v1.wallet import router as wallet_router
from app.core.exception_handler import setup_exception_handlers
from app.core.http_client import HTTPClient
from app.db.database import Base, engine
import app.models  # noqa: F401 - register all models with Base
import logging

logging.basicConfig(level=settings.LOG_LEVEL)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    HTTPClient.start()
    # Create all tables if they don't exist
    Base.metadata.create_all(bind=engine)
    yield
    # Shutdown
    await HTTPClient.stop()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for now, configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

setup_exception_handlers(app)
app.include_router(auth_router)
app.include_router(aadhaar_router)
app.include_router(pan_router)
app.include_router(wallet_router, prefix="/api/v1")

@app.get("/")
def root():
    return {
        "message": "FinUnique Backend is running"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "message": "Backend is running"
    }
