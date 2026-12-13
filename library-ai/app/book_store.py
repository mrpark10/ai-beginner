"""도서관이 '실제로 가진' 책 목록 — 스프링 서버(lesson5) 또는 메모리.

모바일·프론트 과정의 도서관 앱과 '같은 서버, 같은 데이터' 를 봐요.
"""

from typing import Protocol

import httpx


class BookStoreError(Exception):
    pass


class BookStore(Protocol):
    name: str

    def list_books(self) -> list[dict]: ...

    def add_book(self, title: str, author: str) -> dict: ...


class MemoryBookStore:
    """서버가 없을 때 쓰는 연습용 저장소."""

    name = "메모리(연습 모드)"

    def __init__(self, books: list[dict] | None = None):
        self.books = list(
            books
            or [
                {"id": 1, "title": "처음 만나는 파이썬", "author": "김코딩"},
                {"id": 2, "title": "화성 정원사", "author": "이도윤"},
            ]
        )

    def list_books(self) -> list[dict]:
        return list(self.books)

    def add_book(self, title: str, author: str) -> dict:
        book = {
            "id": max((b["id"] for b in self.books), default=0) + 1,
            "title": title,
            "author": author,
        }
        self.books.append(book)
        return book


class SpringBookStore:
    """스프링 lesson5 책 API 호출: GET/POST /lesson5/books"""

    name = "스프링 서버"

    def __init__(self, base_url: str, transport: httpx.BaseTransport | None = None):
        # 주의: httpx 의 base_url 을 쓰면 끝에 '/' 가 붙어서 스프링이 404 를 줄 수 있어요 → 전체 주소를 그대로 써요
        self.url = base_url.rstrip("/")
        self.http = httpx.Client(timeout=5, transport=transport)

    def list_books(self) -> list[dict]:
        return self._call("GET")

    def add_book(self, title: str, author: str) -> dict:
        return self._call("POST", json={"title": title, "author": author})

    def _call(self, method: str, **kwargs):
        try:
            response = self.http.request(method, self.url, **kwargs)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise BookStoreError(f"스프링 서버가 {e.response.status_code} 으로 응답했어요") from e
        except httpx.HTTPError as e:
            raise BookStoreError(
                "스프링 서버에 연결할 수 없어요. 서버가 켜져 있는지 확인하세요."
            ) from e
