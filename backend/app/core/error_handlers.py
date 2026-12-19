
from fastapi import HTTPException

from .exceptions import (
    AIServiceError,
    AIServiceUnavailableError,
    AIServiceTimeoutError,
)


def translate_ai_error(
    exc: AIServiceError,
) -> HTTPException:

    if isinstance(exc, AIServiceTimeoutError):
        status_code = 504

    elif isinstance(exc, AIServiceUnavailableError):
        status_code = 503

    else:
        status_code = 502

    return HTTPException(
        status_code=status_code,
        detail=str(exc),
    )
