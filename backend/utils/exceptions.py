class AppException(Exception):
    """Base exception for all application errors."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class EntityNotFoundError(AppException):
    """Raised when a requested database record is not found."""
    pass

class AuthenticationError(AppException):
    """Raised when authentication or token validation fails."""
    pass

class ValidationError(AppException):
    """Raised when request payload validation fails."""
    pass

class BusinessLogicError(AppException):
    """Raised when a business constraint is violated (e.g. repeating action)."""
    pass
