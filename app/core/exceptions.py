from fastapi import HTTPException, status


def unauthorized_exception(detail: str | None = "Invalid token") -> HTTPException:
    return HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        detail,
        {"WWW-Authenticate": "Bearer"}
    )
