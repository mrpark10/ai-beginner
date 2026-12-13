"""4부(15~20장) 예제가 같이 쓰는 Claude 연결 도우미.

- API 키가 있으면  → 진짜 Claude (anthropic SDK)
- API 키가 없으면  → FakeClaude (연습 모드: 돈 안 들고 인터넷 없이도 예제가 끝까지 돌아가요)

FakeClaude 는 진짜 SDK 와 '같은 모양' 의 응답을 돌려줘요.
그래서 예제 코드는 진짜/가짜를 구분하지 않고 똑같이 쓸 수 있어요.
(모바일 과정의 '연습 모드(메모리 저장소)' 와 같은 아이디어예요.)
"""

from __future__ import annotations

import os
import re
import uuid
from contextlib import contextmanager
from typing import Any, get_args, get_origin

import anthropic
from anthropic.types import Message, TextBlock, ToolUseBlock, Usage

# 기본 모델. 다른 모델을 쓰려면:  CLAUDE_MODEL=claude-haiku-4-5 uv run ...
MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")


def has_api_key() -> bool:
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"))


def get_client(force_fake: bool = False):
    """진짜 클라이언트 또는 연습용 가짜 클라이언트."""
    if has_api_key() and not force_fake:
        return anthropic.Anthropic()  # 키는 환경 변수에서 자동으로 읽어요 (코드에 쓰지 않기!)
    return FakeClaude()


def mode_label(client) -> str:
    return (
        "🧪 연습 모드 (가짜 Claude)"
        if isinstance(client, FakeClaude)
        else f"🌐 진짜 Claude ({MODEL})"
    )


def text_of(response) -> str:
    """응답의 content 블록 중 text 만 이어 붙이기.
    (응답에는 text 말고도 thinking·tool_use 블록이 섞여 올 수 있어요)"""
    return "".join(block.text for block in response.content if block.type == "text")


# ─────────────────────────────────────────────────
# 연습 모드: 가짜 Claude
# ─────────────────────────────────────────────────
_GENERIC = {
    "관련",
    "있어요",
    "있나요",
    "주세요",
    "중에서",
    "자세히",
    "알려",
    "찾아서",
    "가장",
    "좀",
    "그리고",
    "해주세요",
    "안녕하세요",
    "안녕",
    "고마워요",
    "감사합니다",
}
_STOP_WORDS = (
    "해줘",
    "알려줘",
    "찾아줘",
    "으로",
    "해서",
    "을",
    "를",
    "이",
    "가",
    "은",
    "는",
    "에",
    "의",
    "로",
    "해",
    "줘",
)


def _estimate_tokens(text: str) -> int:
    # 진짜 토큰 수는 messages.count_tokens 로 세야 해요. 여기선 '대충' (한국어 ≈ 글자 수)
    return max(1, len(text))


def _flatten(content: Any) -> str:
    if isinstance(content, str):
        return content
    parts = []
    for block in content:
        b = block if isinstance(block, dict) else block.model_dump()
        if b.get("type") == "text":
            parts.append(b["text"])
        elif b.get("type") == "tool_result":
            c = b.get("content")
            parts.append(c if isinstance(c, str) else _flatten(c or []))
    return "\n".join(parts)


def _keywords(text: str) -> list[str]:
    words = []
    for w in re.findall(r"[0-9A-Za-z가-힣]+", text):
        for s in _STOP_WORDS:
            if w.endswith(s) and len(w) > len(s):
                w = w[: -len(s)]
                break
        if len(w) >= 2:
            words.append(w)
    return words


class _FakeMessages:
    def __init__(self, owner: FakeClaude):
        self.owner = owner

    # ── messages.create ──────────────────────────
    def create(
        self,
        *,
        model: str,
        max_tokens: int,
        messages: list,
        system: Any = None,
        tools: list | None = None,
        **_: Any,
    ):
        self.owner.calls.append(
            {"model": model, "messages": messages, "system": system, "tools": tools}
        )
        last = messages[-1]
        last_text = _flatten(last["content"])
        is_tool_result = not isinstance(last["content"], str) and any(
            (b if isinstance(b, dict) else b.model_dump()).get("type") == "tool_result"
            for b in last["content"]
        )
        input_tokens = sum(_estimate_tokens(_flatten(m["content"])) for m in messages)

        if tools and not is_tool_result:
            call = self._pick_tool(last_text, tools)
            if call:
                name, args = call
                block = ToolUseBlock(
                    type="tool_use", id=f"toolu_fake_{uuid.uuid4().hex[:8]}", name=name, input=args
                )
                return self._message([block], "tool_use", model, input_tokens)

        if is_tool_result:
            reply = f"(연습 모드) 도구가 돌려준 결과를 정리했어요:\n{last_text[:400]}"
        elif "<document" in last_text:
            first = re.search(r"<document\s[^>]*>(.*?)</document>", last_text, re.S)
            snippet = first.group(1).strip()[:120] if first else ""
            reply = f"(연습 모드) 참고 문서 [1] 에 따르면: {snippet}"
        else:
            reply = (
                "(연습 모드) API 키가 없어서 가짜 Claude 가 대답해요. "
                f"받은 질문: '{last_text[:60]}'. ANTHROPIC_API_KEY 를 설정하면 진짜 답이 나와요."
            )
        return self._message([TextBlock(type="text", text=reply)], "end_turn", model, input_tokens)

    # ── messages.stream ──────────────────────────
    @contextmanager
    def stream(self, **kwargs: Any):
        final = self.create(**kwargs)

        class _Stream:
            def __init__(self):
                text = text_of(final)
                self.text_stream = (
                    text[i : i + 4] for i in range(0, len(text), 4)
                )  # 4글자씩 흘려보내기

            def get_final_message(self):
                return final

        yield _Stream()

    # ── messages.parse (구조화 출력) ─────────────
    def parse(self, *, output_format: type, **kwargs: Any):
        message = self.create(**kwargs)
        message.parsed_output = _placeholder(output_format)  # type: ignore[attr-defined]
        return message

    # ── messages.count_tokens ────────────────────
    def count_tokens(self, *, messages: list, system: Any = None, **_: Any):
        total = sum(_estimate_tokens(_flatten(m["content"])) for m in messages)
        if isinstance(system, str):
            total += _estimate_tokens(system)

        class _Count:
            input_tokens = total

        return _Count()

    # ── 내부 도우미 ──────────────────────────────
    def _pick_tool(self, text: str, tools: list) -> tuple[str, dict] | None:
        """진짜 Claude 처럼 '이해' 하진 못하고, 아주 단순한 규칙으로 도구를 골라요.
        1) 질문 단어가 도구 설명에 많이 나올수록 점수 ↑
        2) 질문에 숫자가 있으면 숫자 입력을 받는 도구 점수 ↑
        3) 'query' 를 받는 검색 도구는 기본 점수를 조금 줘요 (책을 찾는 질문이 많으니까)
        4) '○○해 줘' 처럼 문장 끝의 동사(하고 싶은 일)가 도구 설명에 있으면 점수 ↑
        5) 따옴표 안의 말('책 제목')은 그대로 입력값으로 써요"""
        quoted = re.findall(r"['‘\"“](.+?)['’\"”]", text)
        rest = text
        for q in quoted:
            rest = rest.replace(q, " ")
        words = [w for w in _keywords(rest) if w not in _GENERIC]
        if not words:
            return None  # 인사처럼 찾을 게 없는 말 → 도구 없이 답
        verb = re.search(r"([가-힣]+?)\s*해\s*(줘|주세요|줄래)?\W*$", rest.strip())
        numbers = re.findall(r"\d+", text)
        best, best_score = None, 0.0
        for tool in tools:
            props = tool.get("input_schema", {}).get("properties", {})
            desc = " ".join(
                [
                    tool.get("description", ""),
                    tool["name"],
                    *(p.get("description", "") for p in props.values()),
                ]
            )
            score = float(sum(1 for w in words if w in desc))
            if verb and verb.group(1) in tool.get("description", ""):
                score += 1
            if numbers and any(p.get("type") == "integer" for p in props.values()):
                score += 1.5
            if "query" in props:
                score += 0.5
            if score > best_score:
                best, best_score = tool, score
        if not best:
            return None
        args: dict[str, Any] = {}
        props = best.get("input_schema", {}).get("properties", {})
        desc = best.get("description", "") + " " + best["name"]
        leftover = " ".join(w for w in words if w not in desc and not w[0].isdigit())
        for key in best.get("input_schema", {}).get("required", []):
            kind = props.get(key, {}).get("type", "string")
            if kind in ("integer", "number"):
                args[key] = int(numbers.pop(0)) if numbers else 1
            elif quoted:
                args[key] = quoted.pop(0)  # 따옴표 안의 말(보통 책 제목)을 먼저 써요
            else:
                args[key] = leftover[:30] or text[:30]
        return best["name"], args

    def _message(self, content: list, stop_reason: str, model: str, input_tokens: int) -> Message:
        out = sum(
            _estimate_tokens(getattr(b, "text", "") or str(getattr(b, "input", "")))
            for b in content
        )
        return Message.model_construct(
            id=f"msg_fake_{uuid.uuid4().hex[:8]}",
            type="message",
            role="assistant",
            model=model,
            content=content,
            stop_reason=stop_reason,
            stop_sequence=None,
            usage=Usage.model_construct(
                input_tokens=input_tokens,
                output_tokens=out,
                cache_read_input_tokens=0,
                cache_creation_input_tokens=0,
            ),
        )


def _placeholder(model_cls: type):
    """Pydantic 모델의 각 필드를 '빈 값' 으로 채운 예시 객체."""
    values = {}
    for name, field in model_cls.model_fields.items():
        t = field.annotation
        origin = get_origin(t)
        if t is str:
            values[name] = "(연습 모드)"
        elif t is int:
            values[name] = 0
        elif t is float:
            values[name] = 0.0
        elif t is bool:
            values[name] = False
        elif origin is list:
            values[name] = []
        elif get_args(t):
            values[name] = get_args(t)[0]  # Literal["a","b"] → "a"
        else:
            values[name] = None
    return model_cls.model_construct(**values)


class _FakeBeta:
    def __init__(self, messages: _FakeMessages):
        self.messages = messages


class FakeClaude:
    """anthropic.Anthropic() 대신 쓰는 연습용 가짜. 호출 기록은 .calls 에 남아요."""

    def __init__(self):
        self.calls: list[dict] = []
        self.messages = _FakeMessages(self)
        self.beta = _FakeBeta(self.messages)  # client.beta.messages.create(...) 도 같은 동작
