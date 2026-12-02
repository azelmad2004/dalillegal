from typing import Generic, List, TypeVar
from pydantic import BaseModel

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int


def clamp_pagination(page: int = 1, page_size: int = 20, max_size: int = 100) -> tuple[int, int, int]:
    safe_page = max(1, page)
    safe_size = max(1, min(page_size, max_size))
    offset = (safe_page - 1) * safe_size
    return safe_page, safe_size, offset
