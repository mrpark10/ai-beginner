"""===== 과제 18 — 도구 사용 · 에이전트 =====  (18장 Tool use, 20장 에이전트)

▶ 채점: uv run pytest homework -k hw18   (API 키 필요 없어요 — 채점기가 '대본대로 말하는 가짜 Claude' 를 넣어 줘요)

1번 WEATHER_TOOL — Claude 에게 보여 줄 도구 설명서(딕셔너리)
    name "get_weather", description 은 한 문장 이상,
    input_schema: city(글자, 필수) 하나만 받는 JSON Schema ("type": "object", "properties", "required")
2번 run_tool(name, args, registry) — registry = {"이름": 함수}. 이름으로 함수를 찾아 **args 로 실행
    (결과 글자, is_error) 튜플을 돌려줘요
    - 성공: (str(결과), False)
    - 없는 도구: ("알 수 없는 도구: 이름", True)
    - 함수가 예외를 던지면: ("에러: 메시지", True)   ← 프로그램이 죽지 않고 Claude 에게 알려 줘요
3번 ask_with_tools(client, question, tools, registry, max_turns=5) — 18장의 도구 반복문
    - client.messages.create(model=..., max_tokens=..., tools=tools, messages=messages)
    - 응답을 통째로 {"role": "assistant", "content": response.content} 로 기록에 붙이기
    - stop_reason 이 "tool_use" 가 아니면 text 블록들을 이어 붙여 돌려주기
    - 아니면 tool_use 블록마다 run_tool → {"type": "tool_result", "tool_use_id": 블록 id, "content": 결과, "is_error": ...}
      결과들을 **한 user 메시지에 모아서** 붙이고 다시 요청
    - max_turns 번 돌아도 안 끝나면 "(도구를 너무 많이 불러서 멈췄어요)"
4번 (20장 사람 확인) ask_with_tools 에 needs_approval(name, args) 를 넘기면, 실행 전에 물어봐요
    False 면 실행하지 않고 tool_result 에 "사용자가 거절했어요" (is_error=True)
"""

MODEL = "claude-opus-5-5"

# TODO 1번
WEATHER_TOOL: dict = {}


def run_tool(name: str, args: dict, registry: dict) -> tuple[str, bool]:
    raise NotImplementedError("TODO 2번")


def ask_with_tools(client, question, tools, registry, max_turns=5, needs_approval=None) -> str:
    raise NotImplementedError("TODO 3번, 4번")
