"""
Custom exceptions for AISB CLI.
"""


class AISBError(Exception):
    """Base exception for AISB CLI."""
    pass


class TaskValidationError(AISBError):
    """Raised when task validation fails."""
    pass


class DockerError(AISBError):
    """Raised when Docker operations fail."""
    pass


class TaskNotFoundError(AISBError):
    """Raised when a requested task cannot be found."""
    pass


class AgentExecutionError(AISBError):
    """Raised when agent execution fails."""
    pass


class EvaluationError(AISBError):
    """Raised when task evaluation fails."""
    pass