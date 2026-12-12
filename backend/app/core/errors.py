"""Domain level exceptions.

Services raise these instead of HTTP exceptions so the business layer stays independent
of the web framework. A single exception handler maps them to HTTP responses.
"""


class AppError(Exception):
    """Base class for expected, user facing errors."""

    status_code: int = 400
    code: str = "bad_request"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class BusinessRuleError(AppError):
    status_code = 400
    code = "business_rule_violation"


class AuthenticationError(AppError):
    status_code = 401
    code = "not_authenticated"


class PermissionDeniedError(AppError):
    status_code = 403
    code = "forbidden"


class NotFoundError(AppError):
    status_code = 404
    code = "not_found"


class ConflictError(AppError):
    status_code = 409
    code = "conflict"
