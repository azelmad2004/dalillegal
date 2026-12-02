from fastapi import HTTPException, status


class AppException(HTTPException):
    def __init__(self, status_code: int, detail: str, code: str = "app_error"):
        super().__init__(status_code=status_code, detail=detail)
        self.code = code


class UnauthorizedException(AppException):
    def __init__(self, detail: str = "Authentication required or token invalid."):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail, code="unauthorized")


class ForbiddenException(AppException):
    def __init__(self, detail: str = "You do not have permission to perform this action."):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail, code="forbidden")


class NotFoundException(AppException):
    def __init__(self, detail: str = "Requested resource not found."):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail, code="not_found")


class ServiceUnavailableException(AppException):
    def __init__(self, detail: str = "External service is currently unavailable."):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=detail,
            code="service_unavailable",
        )
