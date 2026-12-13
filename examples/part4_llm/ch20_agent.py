"""20장 — 에이전트: 스스로 계획하고 여러 도구를 이어 쓰는 AI + 안전장치.

18장과 같은 '도구 루프' 지만 세 가지가 더해져요.
  1) 여러 단계를 스스로 이어가기 (검색 → 상세 조회 → 예약)
  2) 안전장치: 최대 단계 수, 되돌리기 어려운 도구는 사람에게 승인받기
  3) 기록(trace): 무엇을 왜 했는지 남기기
실행: uv run examples/part4_llm/ch20_agent.py
"""

from dataclasses import dataclass, field

from library_tools import RESERVATIONS, RESERVE_TOOL, TOOLS, run_tool
from llm import MODEL, get_client, mode_label, text_of

SYSTEM = """너는 도서관 에이전트야. 학생의 요청을 끝까지 처리해.
- 먼저 필요한 정보를 도구로 확인하고, 확인한 사실만 말해.
- 예약(reserve_book)은 학생이 분명히 원할 때만 해.
- 일을 마치면 무엇을 했는지 한두 문장으로 보고해."""

NEEDS_APPROVAL = {"reserve_book"}  # 사람 승인이 필요한 도구


@dataclass
class AgentResult:
    answer: str
    steps: list[str] = field(default_factory=list)


def run_agent(
    client, task: str, approve=lambda name, args: True, max_steps: int = 8
) -> AgentResult:
    """approve(name, args) -> bool : 위험한 도구를 실행해도 되는지 묻는 함수 (사람 = input, 테스트 = 람다)."""
    messages = [{"role": "user", "content": task}]
    result = AgentResult(answer="")
    for step in range(1, max_steps + 1):
        response = client.messages.create(
            model=MODEL,
            max_tokens=16000,
            system=SYSTEM,
            tools=[*TOOLS, RESERVE_TOOL],
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})
        if response.stop_reason == "refusal":
            result.answer = "이 요청은 처리할 수 없어요."
            return result
        if response.stop_reason != "tool_use":
            result.answer = text_of(response)
            return result

        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            if block.name in NEEDS_APPROVAL and not approve(block.name, block.input):
                output, is_error = "사용자가 이 작업을 승인하지 않았어요. 실행하지 않았어요.", True
            else:
                output, is_error = run_tool(block.name, block.input)
            result.steps.append(f"{step}. {block.name}({block.input}) → {output[:60]}")
            tool_results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": output,
                    "is_error": is_error,
                }
            )
        messages.append({"role": "user", "content": tool_results})

    result.answer = f"(최대 {max_steps}단계에 도달해서 멈췄어요)"
    return result


def ask_human(name: str, args: dict) -> bool:
    reply = input(f"\n⚠️  에이전트가 {name}({args}) 를 실행하려고 해요. 허락할까요? [y/N] ")
    return reply.strip().lower() == "y"


def main() -> None:
    client = get_client()
    print(mode_label(client))
    tasks = [
        "SF 소설 중에서 평점이 가장 높은 책을 찾아서 자세히 알려 줘.",
        "'신경망 첫걸음' 을 민수 이름으로 예약해 줘. 책 id 는 12번이야.",
    ]
    import sys

    approve = ask_human if sys.stdin.isatty() else (lambda name, args: False)  # 자동 실행이면 거절
    for task in tasks:
        print(f"\n🙋 {task}")
        result = run_agent(client, task, approve=approve)
        for s in result.steps:
            print("  🔧", s)
        print("🤖", result.answer)
    print("\n현재 예약 목록:", RESERVATIONS)


if __name__ == "__main__":
    main()
