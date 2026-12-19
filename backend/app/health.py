
import json
import logging
import urllib.request

from sqlalchemy import text

from app.database import engine
from .core.config import settings

logger = logging.getLogger(__name__)

OLLAMA_TAGS_URL = settings.ollama_tags_url


def check_database() -> bool:
    """Verify PostgreSQL connectivity and SQL execution."""
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            return result.scalar() == 1

    except Exception:
        logger.exception("Database readiness check failed")
        return False


def check_ollama() -> bool:
    """Verify Ollama API and required model availability."""
    try:
        with urllib.request.urlopen(
            OLLAMA_TAGS_URL,
            timeout=settings.readiness_timeout
        ) as response:
            data = json.load(response)

        models = {
            model["name"]
            for model in data.get("models", [])
        }

        return settings.ollama_model in models

    except Exception:
        logger.exception("Ollama readiness check failed")
        return False


def get_readiness() -> dict:
    """Determine whether required services are available."""
    database_ready = check_database()
    ollama_ready = check_ollama()

    ready = database_ready and ollama_ready

    return {
        "status": "ready" if ready else "not_ready",
        "services": {
            "fastapi": "healthy",
            "postgresql": (
                "healthy" if database_ready else "unavailable"
            ),
            "ollama": (
                "healthy" if ollama_ready else "unavailable"
            ),
        },
    }
