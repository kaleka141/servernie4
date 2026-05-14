class CustomExceptionA(Exception):
    """Raised when a business rule is violated (e.g. price is negative)."""

    status_code = 422
    message = "Business rule violation"

    def __init__(self, detail: str = message):
        self.detail = detail
        super().__init__(detail)


class CustomExceptionB(Exception):
    """Raised when a requested resource is not found."""

    status_code = 404
    message = "Resource not found"

    def __init__(self, detail: str = message):
        self.detail = detail
        super().__init__(detail)
