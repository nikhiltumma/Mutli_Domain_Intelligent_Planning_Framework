
class AIServiceError(RuntimeError):
    """Base exception for AI service failures."""


class AIServiceUnavailableError(AIServiceError):
    """Raised when the AI service is unavailable."""


class AIServiceTimeoutError(AIServiceError):
    """Raised when an AI service operation times out."""


class AIResponseError(AIServiceError):
    """Raised when an AI response is invalid."""
