"""18장 — 도구 사용(Tool use): Claude 가 우리 함수를 '부르게' 하기.

흐름:  질문 → Claude: "search_books 불러 줘" → 우리: 실행 → 결과 전달 → Claude: 최종 답
실행: uv run examples/part4_llm/ch18_tool_use.py
"""

from library_tools import TOOLS, run_tool
from llm import MODEL, get_client, mode_label, text_of

SYSTEM = (
    "너는 별빛고등학교 도서관의 사서 도우미야. 책에 대한 질문은 반드시 도구로 확인한 뒤 답하고, "
    "도구 결과에 없는 책은 지어내지 마. 답은 존댓말로 짧게."
)


def ask_with_tools(client, question: str, max_turns: int = 5, verbose: bool = True) -> str:
    messages = [{"role": "user", "content": question}]
    for turn in range(1, max_turns + 1):
        response = client.messages.create(
            model=MODEL,
            max_tokens=16000,
            system=SYSTEM,
            tools=TOOLS,
            messages=messages,
        )
        # Claude 의 응답(도구 요청 포함)을 '통째로' 대화 기록에 붙여요
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":  # 도구를 더 안 부르면 끝
            return text_of(response)

        # 요청받은 도구를 모두 실행하고, 결과를 '한 번에' 돌려줘요
        results = []
        for block in response.content:
            if block.type == "tool_use":
                output, is_error = run_tool(block.name, block.input)
                if verbose:
                    print(f"  🔧 [{turn}] {block.name}({block.input}) → {output[:80]}")
                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,  # 어떤 요청에 대한 결과인지 짝 맞추기
                        "content": output,
                        "is_error": is_error,
                    }
                )
        messages.append({"role": "user", "content": results})
    return "(도구를 너무 많이 불러서 멈췄어요)"


def main() -> None:
    client = get_client()
    print(mode_label(client))
    for q in [
        "우주 관련 책 있어요?",
        "어떤 장르가 평균 평점이 제일 높아요?",
        "12번 책 소개 좀 해 주세요",
        "안녕하세요!",  # 도구가 필요 없는 질문 → 바로 답
    ]:
        print(f"\n🙋 {q}")
        print("🤖", ask_with_tools(client, q))


if __name__ == "__main__":
    main()
