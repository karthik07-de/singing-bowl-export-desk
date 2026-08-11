"""Custom API errors.

Every service raises one of these instead of leaking raw exceptions to
the frontend. `main.py` registers a global handler that converts them
into the standard JSON error shape:

    {"success": false, "message": "...", "error": "..."}
"""


class APIError(Exception):
    """Base API error with an HTTP status code."""

    def __init__(self, status_code: int, message: str, error: str | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.message = message
        self.error = error


class ConfigurationError(APIError):
    """Raised when an external service (SERPAPI / Gmail) is not configured.

    The backend starts normally without credentials; these errors surface
    only when the integration is actually called, with a clear message.
    """

    def __init__(self, message: str, error: str | None = None):
        super().__init__(503, message, error or "service not configured")
