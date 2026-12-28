"""FastAPI application entrypoint for AI STARTUP SUCCESS PREDICTION AND VALIDATION SYSTEM."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.routes import router as api_router
from database.connection import ACTIVE_DB_BACKEND, init_database
from utils.config import get_settings
from utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize relational database tables and log active backend on startup."""
    logger.info("Booting %s (DB backend: %s)", settings.APP_NAME, ACTIVE_DB_BACKEND)
    init_database()
    yield
    logger.info("Shutting down %s backend.", settings.APP_NAME)


app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_SUBTITLE,
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled backend exception: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error."})


app.include_router(api_router)


@app.get("/", tags=["System"])
def root() -> dict[str, str]:
    return {
        "application": settings.APP_NAME,
        "subtitle": settings.APP_SUBTITLE,
        "docs": "/docs",
        "health": "/health",
    }
