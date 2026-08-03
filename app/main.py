from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import settings
from app.routes.auth import router as auth_router
from app.routes.aadhaar import router as aadhaar_router
from app.routes.pan import router as pan_router
from app.routes.video_kyc import router as video_kyc_router
from app.routes.user import router as user_router
from app.routes.services import router as services_router, loan_router, payment_router
from app.api.v1.wallet import router as wallet_router
from app.routes.icon_routes import router as icon_router
from app.core.exception_handler import setup_exception_handlers
from app.core.http_client import HTTPClient
from app.db.database import engine
from app.models import Base
import logging

logging.basicConfig(level=settings.LOG_LEVEL)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    HTTPClient.start()
    
    # Run migrations for local dev
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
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
app.include_router(video_kyc_router)
app.include_router(user_router)
app.include_router(services_router)
app.include_router(loan_router)
app.include_router(payment_router)
app.include_router(wallet_router, prefix="/api/v1")
app.include_router(icon_router, prefix="/api/v1")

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
