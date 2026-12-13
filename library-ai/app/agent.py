"""AI 사서 에이전트 — 18장(도구) + 19장(RAG) + 20장(에이전트·승인) 을 합친 것.

대화 기록은 서버 메모리에 '세션' 별로 저장해요 (API 는 기억이 없으니까, 17장).
책 등록처럼 되돌리기 어려운 일은 바로 하지 않고 화면에 '승인' 버튼을 띄워요.
"""

import json
import uuid
from dataclasses import dataclass, field

from .book_store import BookStore, BookStoreError
from .catalog import Catalog
from .guide import Guide
from .llm import FALLBACK_MODELS, FakeClaude

SYSTEM = """너는 별빛고등학교 도서관의 AI 사서야.
- 책 추천·검색은 search_catalog, recommend_similar 도구로 확인한 책만 말해. 없는 책을 지어내지 마.
- 도서관 규칙(대출·연체·운영 시간 등)은 library_rules 도구로 찾아서 답하고, 안내문에 없으면 사서 선생님께 문의하라고 해.
- 도서관이 지금 가진 책 목록은 list_library_books 로 확인해.
- 책 등록(add_library_book)은 학생이 등록을 분명히 요청했을 때만 해.
- 학생에게 존댓말로, 핵심만 짧게 답해."""

TOOLS = [
    {
        "name": "search_catalog",
        "description": "도서 카탈로그에서 주제·장르·작가·내용으로 책을 검색한다.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "검색어. 예: '우주 모험', '추리'"}
            },
            "required": ["query"],
            "additionalProperties": False,
        },
    },
    {
        "name": "recommend_similar",
        "description": "책 제목을 받아 내용이 비슷한 책을 추천한다. '이 책 재밌었는데 비슷한 거' 같은 요청에 사용한다.",
        "input_schema": {
            "type": "object",
            "properties": {"title": {"type": "string", "description": "기준이 되는 책 제목"}},
            "required": ["title"],
            "additionalProperties": False,
        },
    },
    {
        "name": "library_rules",
        "description": "도서관 이용 안내문에서 질문과 관련된 규칙(대출, 연장, 연체, 예약, 운영 시간, 열람실)을 찾는다.",
        "input_schema": {
            "type": "object",
            "properties": {"question": {"type": "string", "description": "규칙에 대한 질문"}},
            "required": ["question"],
            "additionalProperties": False,
        },
    },
    {
        "name": "list_library_books",
        "description": "도서관 서버에 있는(지금 가진) 책 목록을 가져온다.",
        "input_schema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "add_library_book",
        "description": "도서관 서버에 새 책을 등록한다. 실제 데이터가 바뀌므로 학생이 등록을 요청할 때만 사용한다.",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "책 제목"},
                "author": {"type": "string", "description": "저자"},
            },
            "required": ["title", "author"],
            "additionalProperties": False,
        },
    },
]
NEEDS_APPROVAL = {"add_library_book"}
MAX_STEPS = 6


@dataclass
class Reply:
    session_id: str
    answer: str | None
    steps: list[str] = field(default_factory=list)
    pending: dict | None = None  # 승인 기다리는 작업 {"tool": ..., "input": ...}


@dataclass
class _Session:
    messages: list = field(default_factory=list)
    pending_call: dict | None = None  # {"id","name","input","done": [먼저 실행한 tool_result 들]}


class Librarian:
    def __init__(self, client, model: str, catalog: Catalog, guide: Guide, store: BookStore):
        self.client = client
        self.model = model
        self.catalog = catalog
        self.guide = guide
        self.store = store
        self.sessions: dict[str, _Session] = {}

    @property
    def practice_mode(self) -> bool:
        return isinstance(self.client, FakeClaude)

    # ── 공개 메서드 ──────────────────────────────
    def chat(self, text: str, session_id: str | None = None) -> Reply:
        session_id = session_id if session_id in self.sessions else uuid.uuid4().hex
        session = self.sessions.setdefault(session_id, _Session())
        if session.pending_call:
            return Reply(
                session_id,
                "먼저 위의 작업을 승인하거나 거절해 주세요.",
                pending=self._pending_view(session),
            )
        session.messages.append({"role": "user", "content": text})
        return self._loop(session_id, session, steps=[])

    def confirm(self, session_id: str, approve: bool) -> Reply:
        session = self.sessions.get(session_id)
        if not session or not session.pending_call:
            return Reply(session_id, "승인을 기다리는 작업이 없어요.")
        call, session.pending_call = session.pending_call, None
        steps: list[str] = []
        if approve:
            output, is_error = self._run_tool(call["name"], call["input"])
            steps.append(f"✅ 승인 → {call['name']}({call['input']}) → {output[:60]}")
        else:
            output, is_error = "사용자가 이 작업을 거절했어요. 실행하지 않았어요.", True
            steps.append(f"❌ 거절 → {call['name']}")
        results = [*call["done"], _tool_result(call["id"], output, is_error)]
        session.messages.append({"role": "user", "content": results})
        return self._loop(session_id, session, steps)

    # ── 에이전트 루프 ────────────────────────────
    def _loop(self, session_id: str, session: _Session, steps: list[str]) -> Reply:
        for _ in range(MAX_STEPS):
            response = self._create(session.messages)
            session.messages.append({"role": "assistant", "content": response.content})
            if response.stop_reason == "refusal":
                return Reply(session_id, "죄송해요, 이 요청은 도와드릴 수 없어요.", steps)
            if response.stop_reason != "tool_use":
                return Reply(session_id, _text(response), steps)

            done = []
            for block in response.content:
                if block.type != "tool_use":
                    continue
                if block.name in NEEDS_APPROVAL and session.pending_call:
                    # 승인은 한 번에 하나씩. 모든 tool_use 에는 반드시 tool_result 를 돌려줘야 해요
                    done.append(
                        _tool_result(
                            block.id,
                            "승인은 한 번에 하나씩만 받을 수 있어요. 다음에 다시 요청하세요.",
                            True,
                        )
                    )
                    continue
                if block.name in NEEDS_APPROVAL:
                    # 나머지 도구 결과는 모아 두고, 승인 버튼을 띄우며 멈춰요
                    session.pending_call = {
                        "id": block.id,
                        "name": block.name,
                        "input": dict(block.input),
                        "done": done,
                    }
                    continue
                output, is_error = self._run_tool(block.name, block.input)
                steps.append(f"🔧 {block.name}({block.input}) → {output[:60]}")
                done.append(_tool_result(block.id, output, is_error))
            if session.pending_call:
                session.pending_call["done"] = done
                return Reply(session_id, None, steps, pending=self._pending_view(session))
            session.messages.append({"role": "user", "content": done})
        return Reply(session_id, "작업이 너무 길어져서 멈췄어요. 질문을 나눠서 해 주세요.", steps)

    def _create(self, messages: list):
        kwargs = dict(
            model=self.model, max_tokens=16000, system=SYSTEM, tools=TOOLS, messages=messages
        )
        if self.model in FALLBACK_MODELS and not self.practice_mode:
            # 안전 분류기가 거절하면 서버가 추천 모델로 다시 시도 (beta 기능)
            return self.client.beta.messages.create(
                betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kwargs
            )
        return self.client.messages.create(**kwargs)

    def _run_tool(self, name: str, args: dict) -> tuple[str, bool]:
        try:
            if name == "search_catalog":
                result = self.catalog.search(args["query"])
            elif name == "recommend_similar":
                result = self.catalog.similar(args["title"])
            elif name == "library_rules":
                result = self.guide.search(args["question"])
            elif name == "list_library_books":
                result = self.store.list_books()
            elif name == "add_library_book":
                result = self.store.add_book(args["title"], args["author"])
            else:
                return f"알 수 없는 도구: {name}", True
            return json.dumps(result, ensure_ascii=False), False
        except (BookStoreError, KeyError, ValueError) as e:
            return f"오류: {e}", True

    @staticmethod
    def _pending_view(session: _Session) -> dict:
        call = session.pending_call or {}
        return {"tool": call.get("name"), "input": call.get("input")}


def _tool_result(tool_use_id: str, output: str, is_error: bool) -> dict:
    return {
        "type": "tool_result",
        "tool_use_id": tool_use_id,
        "content": output,
        "is_error": is_error,
    }


def _text(response) -> str:
    return "".join(b.text for b in response.content if b.type == "text")
