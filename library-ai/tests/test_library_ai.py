import anthropic
import httpx
import pytest
from app.book_store import BookStoreError, MemoryBookStore, SpringBookStore
from app.catalog import Catalog
from app.config import Settings
from app.guide import Guide
from app.main import create_app
from fastapi.testclient import TestClient
from stub_server import StubAnthropic, message, text, tool_use

FAKE = Settings(model="claude-opus-5-5", book_api_url=None, has_api_key=False)


# ── 머신러닝 · 검색 부분 ─────────────────────────
def test_catalog_search_and_similar():
    catalog = Catalog()
    assert catalog.search("우주 여행")[0]["title"] == "은하 철도의 소년"
    similar = [b["title"] for b in catalog.similar("기계는 꿈을 꾸는가")]
    assert "기계는 꿈을 꾸는가" not in similar and len(similar) == 3


def test_guide_finds_rule():
    top = Guide().search("책은 몇 권까지 빌려요?")
    assert any("5권" in c["text"] for c in top)


# ── 스프링 저장소 (가짜 HTTP) ─────────────────────
def test_spring_store_calls_lesson5_api():
    seen = []

    def handler(request: httpx.Request):
        seen.append((request.method, request.url.path))
        if request.method == "POST":
            return httpx.Response(200, json={"id": 3, **__import__("json").loads(request.content)})
        return httpx.Response(200, json=[{"id": 1, "title": "A", "author": "B"}])

    store = SpringBookStore("http://spring/lesson5/books", transport=httpx.MockTransport(handler))
    assert store.list_books()[0]["title"] == "A"
    assert store.add_book("새 책", "저자")["id"] == 3
    assert seen == [("GET", "/lesson5/books"), ("POST", "/lesson5/books")]


def test_spring_store_errors_are_friendly():
    def down(request):
        raise httpx.ConnectError("refused")

    store = SpringBookStore("http://spring/lesson5/books", transport=httpx.MockTransport(down))
    with pytest.raises(BookStoreError, match="연결할 수 없어요"):
        store.list_books()


# ── API (연습 모드) ──────────────────────────────
@pytest.fixture
def api():
    return TestClient(create_app(FAKE, store=MemoryBookStore()))


def test_health_and_index(api):
    health = api.get("/api/health").json()
    assert health["llm"].startswith("연습 모드") and health["book_store"].startswith("메모리")
    assert "AI 사서" in api.get("/").text


def test_search_recommend_books_endpoints(api):
    assert api.get("/api/search", params={"q": "추리"}).json()[0]["genre"] == "추리"
    assert len(api.get("/api/recommend", params={"title": "화성 정원사"}).json()) == 3
    assert api.get("/api/books").json()[0]["title"] == "처음 만나는 파이썬"


def test_chat_in_practice_mode_uses_tools(api):
    reply = api.post("/api/chat", json={"message": "우주 관련 책 검색해 주세요"}).json()
    assert reply["session_id"] and reply["steps"] and "search_catalog" in reply["steps"][0]
    assert reply["answer"]


def test_chat_validates_input(api):
    assert api.post("/api/chat", json={"message": ""}).status_code == 422


# ── 진짜 SDK + 가짜 Claude 서버: 승인 흐름 ────────
@pytest.fixture
def stubbed():
    stubs = []

    def make(replies):
        stub = StubAnthropic(replies)
        stubs.append(stub)
        store = MemoryBookStore()
        client = anthropic.Anthropic(api_key="test", base_url=stub.url, max_retries=0)
        settings = Settings(model="claude-opus-5-5", book_api_url=None, has_api_key=True)
        return TestClient(create_app(settings, store=store, client=client)), stub, store

    yield make
    for s in stubs:
        s.close()


def test_add_book_waits_for_approval_then_runs(stubbed):
    api, stub, store = stubbed(
        [
            message(
                [tool_use("t1", "add_library_book", {"title": "새 책", "author": "나"})], "tool_use"
            ),
            message([text("'새 책' 을 등록했어요.")]),
        ]
    )
    first = api.post("/api/chat", json={"message": "새 책 등록해 줘"}).json()
    assert first["answer"] is None and first["pending"] == {
        "tool": "add_library_book",
        "input": {"title": "새 책", "author": "나"},
    }
    assert len(store.books) == 2  # 아직 등록 안 됨

    # 승인 전에 다른 말을 하면 막아요
    blocked = api.post(
        "/api/chat", json={"message": "딴 얘기", "session_id": first["session_id"]}
    ).json()
    assert blocked["pending"] and "승인" in blocked["answer"]

    done = api.post(
        "/api/chat/confirm", json={"session_id": first["session_id"], "approve": True}
    ).json()
    assert done["answer"] == "'새 책' 을 등록했어요." and store.books[-1]["title"] == "새 책"
    body = stub.requests[1]["body"]
    assert body["messages"][-1]["content"][0]["tool_use_id"] == "t1"
    # opus 5.5 는 거절 시 다른 모델로 재시도하는 fallbacks 를 켜요
    assert body["fallbacks"] == "default"
    assert "server-side-fallback-2026-07-01" in stub.requests[0]["headers"]["anthropic-beta"]


def test_reject_sends_error_result(stubbed):
    api, stub, store = stubbed(
        [
            message(
                [tool_use("t1", "add_library_book", {"title": "X", "author": "Y"})], "tool_use"
            ),
            message([text("등록하지 않았어요.")]),
        ]
    )
    sid = api.post("/api/chat", json={"message": "X 등록"}).json()["session_id"]
    done = api.post("/api/chat/confirm", json={"session_id": sid, "approve": False}).json()
    assert done["answer"] == "등록하지 않았어요." and len(store.books) == 2
    assert stub.requests[1]["body"]["messages"][-1]["content"][0]["is_error"] is True


def test_session_keeps_history(stubbed):
    api, stub, _ = stubbed([message([text("안녕하세요")]), message([text("다시 반가워요")])])
    sid = api.post("/api/chat", json={"message": "안녕"}).json()["session_id"]
    api.post("/api/chat", json={"message": "또 왔어", "session_id": sid})
    assert [m["role"] for m in stub.requests[1]["body"]["messages"]] == [
        "user",
        "assistant",
        "user",
    ]


def test_refusal_answer(stubbed):
    api, _, _ = stubbed([message([], "refusal")])
    assert "도와드릴 수 없어요" in api.post("/api/chat", json={"message": "..."}).json()["answer"]
