"""Database engine management with PostgreSQL primary and optional SQLite fallback."""

from collections.abc import Generator
from typing import Optional

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from utils.config import get_settings
from utils.logger import get_logger

logger = get_logger(__name__)


class Base(DeclarativeBase):
    """Declarative base for all ORM entities."""


def _build_engine_with_fallback() -> tuple[Engine, str]:
    """Connect to PostgreSQL first; fall back to SQLite if enabled and PostgreSQL is offline."""
    settings = get_settings()
    pg_url = settings.postgresql_url
    try:
        pg_engine = create_engine(
            pg_url,
            pool_pre_ping=True,
            connect_args={"connect_timeout": 1},
        )
        with pg_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Connected to primary PostgreSQL database.")
        return pg_engine, "postgresql"
    except SQLAlchemyError as exc:
        logger.warning("Primary PostgreSQL unreachable (%s).", exc.__class__.__name__)
        if settings.ALLOW_SQLITE_FALLBACK:
            sqlite_url = settings.sqlite_url
            sq_engine = create_engine(
                sqlite_url,
                pool_pre_ping=True,
                connect_args={"check_same_thread": False},
            )
            logger.info("Activated local development SQLite fallback at %s", settings.SQLITE_DB_PATH)
            return sq_engine, "sqlite_fallback"
        return create_engine(pg_url, pool_pre_ping=True, connect_args={"connect_timeout": 1}), "postgresql_offline"


engine, ACTIVE_DB_BACKEND = _build_engine_with_fallback()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Provide a transactional SQLAlchemy session per FastAPI request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_db_status(target_engine: Optional[Engine] = None) -> tuple[bool, str]:
    """Verify database connectivity and report active backend dialect."""
    eng = target_engine or engine
    try:
        with eng.connect() as conn:
            conn.execute(text("SELECT 1"))
        dialect = eng.dialect.name
        return True, f"connected ({dialect})"
    except SQLAlchemyError as exc:
        return False, f"disconnected ({exc.__class__.__name__})"


def init_database(target_engine: Optional[Engine] = None) -> bool:
    """Create all ORM tables if reachable."""
    eng = target_engine or engine
    try:
        import database.models  # noqa: F401

        Base.metadata.create_all(bind=eng)
        logger.info("Database tables verified/created on %s.", eng.dialect.name)
        return True
    except SQLAlchemyError as exc:
        logger.error("Failed to initialize database tables: %s", exc)
        return False
