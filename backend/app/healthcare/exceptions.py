class HealthcareError(Exception):
    """Base exception for healthcare operations."""


class DuplicateResourceError(HealthcareError):
    """Raised when a resource code already exists."""


class ResourceNotFoundError(HealthcareError):
    """Raised when a requested resource does not exist."""


class HealthcarePersistenceError(HealthcareError):
    """Raised when a database operation fails."""

class InvalidHealthcareGoalError(HealthcareError):
    """Raised when a goal is outside the healthcare domain."""


class CompletedTaskError(HealthcareError):
    """Raised when an activity targets a completed task."""