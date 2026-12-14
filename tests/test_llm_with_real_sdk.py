"""진짜 anthropic SDK + 가짜 HTTP 서버로 4부 코드의 '요청 모양' 을 검증."""

import anthropic
import pytest
from stub_server import StubAnthropic, message, text, tool_use


@pytest.fixture
def make_client():
    servers = []

    def _make(replies):
        stub = StubAnthropic(replies)
        servers.append(stub)
        return anthropic.Anthropic(api_key="test-key", base_url=stub.url, max_retries=0), stub

    yield _make
    for s in servers:
        s.close()


def test_basic_call_sends_model_and_reads_text(make_client):
    import ch17_claude_api as ch17

    client, stub = make_client([message([text("리스트는 바꿀 수 있고 튜플은 못 바꿔요.")])])
    assert ch17.basic(client) == "리스트는 바꿀 수 있고 튜플은 못 바꿔요."
    body = stub.requests[0]["body"]
    assert stub.requests[0]["path"] == "/v1/messages"
    assert body["model"] == ch17.MODEL
    assert body["messages"][0]["role"] == "user"
    assert (
        "test-key" in stub.requests[0]["headers"]["authorization"]
    )  # 키는 SDK 가 헤더에 넣어 줘요


def test_chat_resends_whole_history(make_client):
    import ch17_claude_api as ch17

    client, stub = make_client(
        [message([text("반가워요 민수님")]), message([text("민수님이에요")])]
    )
    chat = ch17.Chat(client)
    chat.send("내 이름은 민수야.")
    assert chat.send("내 이름이 뭐라고?") == "민수님이에요"
    second = stub.requests[1]["body"]["messages"]
    assert [m["role"] for m in second] == ["user", "assistant", "user"]
    assert second[1]["content"][0]["text"] == "반가워요 민수님"


def test_structured_output_sends_schema_and_parses(make_client):
    import ch17_claude_api as ch17

    payload = '{"title": "기계는 꿈을 꾸는가", "author": "이도윤", "year": 2024, "genres": ["SF", "로봇"]}'
    client, stub = make_client([message([text(payload)])])
    book = ch17.structured(client)
    assert book.year == 2024 and book.genres == ["SF", "로봇"]
    fmt = stub.requests[0]["body"]["output_config"]["format"]
    assert fmt["type"] == "json_schema"
    assert set(fmt["schema"]["properties"]) == {"title", "author", "year", "genres"}


def test_effort_goes_into_output_config(make_client):
    import ch17_claude_api as ch17

    client, stub = make_client([message([text("408")])])
    assert ch17.with_effort(client, "low") == "408"
    assert stub.requests[0]["body"]["output_config"] == {"effort": "low"}


def test_tool_loop_runs_tool_and_returns_result_with_matching_id(make_client):
    import ch18_tool_use as ch18

    client, stub = make_client(
        [
            message(
                [text("찾아볼게요."), tool_use("toolu_1", "search_books", {"query": "우주"})],
                "tool_use",
            ),
            message([text("'은하 철도의 소년' 이 있어요.")]),
        ]
    )
    answer = ch18.ask_with_tools(client, "우주 책 있어요?", verbose=False)
    assert answer == "'은하 철도의 소년' 이 있어요."
    first, second = (r["body"] for r in stub.requests)
    assert {t["name"] for t in first["tools"]} == {"search_books", "get_book", "genre_stats"}
    result = second["messages"][-1]["content"][0]
    assert result["type"] == "tool_result" and result["tool_use_id"] == "toolu_1"
    assert "은하 철도의 소년" in result["content"]
    assert second["messages"][1]["content"][1]["type"] == "tool_use"  # 도구 요청도 기록에 남아야 함


def test_tool_error_is_reported_not_raised(make_client):
    import ch18_tool_use as ch18

    client, stub = make_client(
        [
            message([tool_use("toolu_9", "get_book", {"book_id": 999})], "tool_use"),
            message([text("그 책은 없어요.")]),
        ]
    )
    assert ch18.ask_with_tools(client, "999번 책", verbose=False) == "그 책은 없어요."
    result = stub.requests[1]["body"]["messages"][-1]["content"][0]
    assert result["is_error"] is True and "없어요" in result["content"]


def test_agent_asks_approval_before_reserving(make_client):
    import ch20_agent as ch20

    from library_tools import RESERVATIONS

    RESERVATIONS.clear()
    replies = [
        message([tool_use("t1", "reserve_book", {"book_id": 12, "student": "민수"})], "tool_use"),
        message([text("승인이 없어 예약하지 않았어요.")]),
    ]
    client, stub = make_client(replies)
    asked = []
    result = ch20.run_agent(client, "12번 예약해 줘", approve=lambda n, a: asked.append(n) or False)
    assert asked == ["reserve_book"] and RESERVATIONS == []
    assert stub.requests[1]["body"]["messages"][-1]["content"][0]["is_error"] is True
    assert result.answer == "승인이 없어 예약하지 않았어요."

    client, _ = make_client([replies[0], message([text("예약했어요.")])])
    ch20.run_agent(client, "12번 예약해 줘", approve=lambda n, a: True)
    assert RESERVATIONS == [{"book_id": 12, "student": "민수"}]


def test_agent_stops_at_max_steps(make_client):
    import ch20_agent as ch20

    loop = [message([tool_use(f"t{i}", "genre_stats", {})], "tool_use") for i in range(3)]
    client, stub = make_client(loop)
    result = ch20.run_agent(client, "계속 통계", max_steps=3)
    assert "최대 3단계" in result.answer and len(stub.requests) == 3


def test_refusal_is_handled(make_client):
    import ch17_claude_api as ch17

    client, _ = make_client([message([], "refusal")])
    assert ch17.safe_ask(client, "...") == "이 요청에는 답할 수 없어요."


def test_ax_classify_sends_schema_and_system(make_client):
    import ch24_ax_pipeline as ch24

    payload = '{"category": "시설", "urgent": true, "summary": "콘센트 탄 냄새", "confident": true}'
    client, stub = make_client([message([text(payload)])])
    result = ch24.classify(client, "콘센트에서 탄 냄새가 나요")
    assert result.category == "시설" and result.urgent is True
    body = stub.requests[0]["body"]
    assert "건의함" in body["system"]
    schema = body["output_config"]["format"]["schema"]
    assert set(schema["properties"]) == {"category", "urgent", "summary", "confident"}
    assert schema["properties"]["category"]["enum"] == ["시설", "도서요청", "운영", "칭찬", "기타"]
