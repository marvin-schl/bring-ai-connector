"""
Custom exceptions for Bring! Connector.
"""


class BringError(Exception):
    """Base exception for all Bring! related errors"""
    pass


class BringAuthenticationError(BringError):
    """Raised when authentication fails"""
    pass


class BringListNotFoundError(BringError):
    """Raised when a list is not found"""
    pass


class BringItemNotFoundError(BringError):
    """Raised when an item is not found"""
    pass


class BringAPIError(BringError):
    """Raised when the Bring! API returns an error"""
    pass


class BringValidationError(BringError):
    """Raised when validation fails"""
    pass


class BringConfigurationError(BringError):
    """Raised when configuration is invalid"""
    pass
