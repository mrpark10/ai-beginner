"""AI 사서 웹 서버 (FastAPI).

실행 (ai-beginner 폴더에서):
  uv run uvicorn app.main:app --app-dir library-ai --reload --port 8000
  → http://localhost:8000
"""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from .agent import Librarian
from .book_store import BookStore, BookStoreError, MemoryBookStore, SpringBookStore
from .catalog import Catalog
from .config import Settings, load_settings
from .guide import Guide
from .llm import make_client

STATIC = Path(__file__).parent / "static"


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=1000)
    session_id: str | None = None


class ConfirmIn(BaseModel):
    session_id: str
    approve: bool


def create_app(
    settings: Settings | None = None, store: BookStore | None = None, client=None
) -> FastAPI:
    """설정·저장소·클라이언트를 밖에서 넣을 수 있게 해서 테스트하기 쉽게 만들어요."""
    settings = settings or load_settings()
    store = store or (
        SpringBookStore(settings.book_api_url) if settings.book_api_url else MemoryBookStore()
    )
    catalog = Catalog()
    librarian = Librarian(client or make_client(settings), settings.model, catalog, Guide(), store)
    app = FastAPI(title="AI 사서")

    @app.get("/")
    def index():
        return FileResponse(STATIC / "index.html")

    @app.get("/api/health")
    def health():
        return {
            "status": "ok",
            "llm": "연습 모드(가짜 Claude)" if librarian.practice_mode else settings.model,
            "book_store": store.name,
        }

    @app.get("/api/search")
    def search(q: str):
        return catalog.search(q)

    @app.get("/api/recommend")
    def recommend(title: str, k: int = 3):
        return catalog.similar(title, k)

    @app.get("/api/books")
    def books():
        try:
            return store.list_books()
        except BookStoreError as e:
            raise HTTPException(status_code=502, detail=str(e)) from e

    @app.post("/api/chat")
    def chat(body: ChatIn):
        return librarian.chat(body.message, body.session_id).__dict__

    @app.post("/api/chat/confirm")
    def confirm(body: ConfirmIn):
        return librarian.confirm(body.session_id, body.approve).__dict__

    return app


app = create_app()
