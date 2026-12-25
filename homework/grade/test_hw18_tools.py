"""과제 18 채점기 — 대본대로 말하는 가짜 Claude 로 도구 반복문을 검사해요"""

from anthropic.types import Message, TextBlock, ToolUseBlock, Usage
from hw18_tools import WEATHER_TOOL, ask_with_tools, run_tool


def msg(content, stop):
    return Message(
        id="msg_test",
        type="message",
        role="assistant",
        model="claude-opus-5-5",
        content=content,
        stop_reason=stop,
        stop_sequence=None,
        usage=Usage(input_tokens=10, output_tokens=10),
    )


class ScriptedClient:
    """create() 가 불릴 때마다 script 에서 하나씩 꺼내 줘요. 받은 messages 는 calls 에 복사해 둬요."""

    def __init__(self, script):
        self.script = list(script)
        self.calls = []
        self.messages = self

    def create(self, **kwargs):
        self.calls.append({**kwargs, "messages": list(kwargs["messages"])})
        return self.script.pop(0)


REGISTRY = {
    "get_weather": lambda city: f"{city}: 맑음 3도",
    "divide": lambda a, b: a / b,
}


def test_1_tool_schema():
    assert WEATHER_TOOL["name"] == "get_weather"
    assert len(WEATHER_TOOL["description"]) >= 10
    schema = WEATHER_TOOL["input_schema"]
    assert schema["type"] == "object"
    assert schema["properties"]["city"]["type"] == "string"
    assert schema["required"] == ["city"]


def test_2_run_tool():
    assert run_tool("get_weather", {"city": "대전"}, REGISTRY) == ("대전: 맑음 3도", False)
    assert run_tool("divide", {"a": 6, "b": 3}, REGISTRY) == ("2.0", False)
    assert run_tool("fly", {}, REGISTRY) == ("알 수 없는 도구: fly", True)
    out, err = run_tool("divide", {"a": 1, "b": 0}, REGISTRY)
    assert err is True and out.startswith("에러:")


def test_3_도구없이_바로_답():
    client = ScriptedClient([msg([TextBlock(type="text", text="안녕하세요!")], "end_turn")])
    assert ask_with_tools(client, "안녕", [WEATHER_TOOL], REGISTRY) == "안녕하세요!"
    assert client.calls[0]["tools"] == [WEATHER_TOOL]
    assert client.calls[0]["messages"] == [{"role": "user", "content": "안녕"}]


def test_3_도구_두개를_한번에():
    first = msg(
        [
            TextBlock(type="text", text="날씨를 볼게요."),
            ToolUseBlock(type="tool_use", id="toolu_1", name="get_weather", input={"city": "대전"}),
            ToolUseBlock(type="tool_use", id="toolu_2", name="get_weather", input={"city": "부산"}),
        ],
        "tool_use",
    )
    final = msg(
        [TextBlock(type="text", text="대전 맑음, "), TextBlock(type="text", text="부산 맑음")],
        "end_turn",
    )
    client = ScriptedClient([first, final])
    answer = ask_with_tools(client, "대전이랑 부산 날씨", [WEATHER_TOOL], REGISTRY)
    assert answer == "대전 맑음, 부산 맑음"

    second = client.calls[1]["messages"]
    assert len(second) == 3, "user → assistant(도구 요청) → user(결과 모음) 순서여야 해요"
    assert second[1] == {"role": "assistant", "content": first.content}
    results = second[2]["content"]
    assert second[2]["role"] == "user"
    assert [r["tool_use_id"] for r in results] == ["toolu_1", "toolu_2"]
    assert all(r["type"] == "tool_result" and r["is_error"] is False for r in results)
    assert results[1]["content"] == "부산: 맑음 3도"


def test_3_에러도_전달():
    first = msg(
        [ToolUseBlock(type="tool_use", id="t1", name="divide", input={"a": 1, "b": 0})], "tool_use"
    )
    client = ScriptedClient(
        [first, msg([TextBlock(type="text", text="0으로는 못 나눠요")], "end_turn")]
    )
    ask_with_tools(client, "1 나누기 0", [], REGISTRY)
    result = client.calls[1]["messages"][2]["content"][0]
    assert result["is_error"] is True


def test_3_max_turns():
    loop = [
        msg(
            [ToolUseBlock(type="tool_use", id=f"t{i}", name="get_weather", input={"city": "서울"})],
            "tool_use",
        )
        for i in range(3)
    ]
    client = ScriptedClient(loop)
    assert (
        ask_with_tools(client, "계속", [WEATHER_TOOL], REGISTRY, max_turns=3)
        == "(도구를 너무 많이 불러서 멈췄어요)"
    )
    assert len(client.calls) == 3


def test_4_사람_확인():
    called = []
    registry = {"delete_book": lambda book_id: called.append(book_id) or "삭제함"}
    first = msg(
        [ToolUseBlock(type="tool_use", id="t1", name="delete_book", input={"book_id": 3})],
        "tool_use",
    )
    client = ScriptedClient([first, msg([TextBlock(type="text", text="취소했어요")], "end_turn")])
    asked = []

    def approve(name, args):
        asked.append((name, args))
        return False

    ask_with_tools(client, "3번 책 지워", [], registry, needs_approval=approve)
    assert asked == [("delete_book", {"book_id": 3})]
    assert called == [], "거절했는데 실행됐어요!"
    result = client.calls[1]["messages"][2]["content"][0]
    assert result["is_error"] is True and "거절" in result["content"]
