from typing import Optional

class AppException(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400, details: Optional[dict] = None):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(message)

class AuthRequiredException(AppException):
    def __init__(self, message: str = "Authentication credentials were not provided"):
        super().__init__(code="AUTH_REQUIRED", message=message, status_code=401)

class InvalidCredentialsException(AppException):
    def __init__(self, message: str = "Invalid email or password"):
        super().__init__(code="INVALID_CREDENTIALS", message=message, status_code=401)

class ForbiddenException(AppException):
    def __init__(self, message: str = "You do not have permission to access this resource"):
        super().__init__(code="FORBIDDEN", message=message, status_code=403)

class NotFoundException(AppException):
    def __init__(self, code: str = "NOT_FOUND", message: str = "The requested resource was not found"):
        super().__init__(code=code, message=message, status_code=404)

class ValidationException(AppException):
    def __init__(self, message: str = "Request validation failed", details: Optional[dict] = None):
        super().__init__(code="VALIDATION_ERROR", message=message, status_code=422, details=details)
