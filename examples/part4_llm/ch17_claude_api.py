"""17장 — Claude API 사용하기.

1) 기본 호출  2) system  3) 대화 이어가기  4) 스트리밍  5) 토큰·비용
6) 구조화 출력(Pydantic)  7) effort  8) 에러 처리
실행: uv run examples/part4_llm/ch17_claude_api.py
"""

import anthropic
from pydantic import BaseModel

from llm import MODEL, get_client, mode_label, text_of


def title(text: str) -> None:
    print(f"\n{'=' * 10} {text} {'=' * 10}")


# ── 1. 기본 호출 ────────────────────────────────
def basic(client) -> str:
    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,  # 답변 길이 '상한' (넘으면 중간에 잘려요)
        messages=[{"role": "user", "content": "파이썬 리스트와 튜플의 차이를 한 문장으로."}],
    )
    print("stop_reason:", response.stop_reason)  # end_turn = 정상 종료
    return text_of(response)


# ── 2. system 프롬프트 ──────────────────────────
def with_system(client) -> str:
    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        system="너는 초등학생 눈높이로 설명하는 선생님이야. 비유를 하나 꼭 써.",
        messages=[{"role": "user", "content": "인공지능이 뭐예요?"}],
    )
    return text_of(response)


# ── 3. 대화 이어가기 ────────────────────────────
class Chat:
    """API 는 이전 대화를 기억하지 못해요. 그래서 '대화 기록' 을 우리가 들고 있다가 매번 다 보내요."""

    def __init__(self, client, system: str | None = None):
        self.client = client
        self.system = system
        self.messages: list[dict] = []

    def send(self, text: str) -> str:
        self.messages.append({"role": "user", "content": text})
        kwargs = {"system": self.system} if self.system else {}
        response = self.client.messages.create(
            model=MODEL, max_tokens=16000, messages=self.messages, **kwargs
        )
        # content 를 '통째로' 저장해요 (text 만 뽑아 저장하면 thinking 같은 블록이 사라져요)
        self.messages.append({"role": "assistant", "content": response.content})
        return text_of(response)


# ── 4. 스트리밍 ─────────────────────────────────
def streaming(client) -> str:
    with client.messages.stream(
        model=MODEL,
        max_tokens=64000,
        messages=[{"role": "user", "content": "도서관을 주제로 짧은 시를 4줄로 써 줘."}],
    ) as stream:
        for piece in stream.text_stream:  # 글자가 만들어지는 대로 받기
            print(piece, end="", flush=True)
        final = stream.get_final_message()  # 다 끝난 뒤 전체 응답
    print()
    return text_of(final)


# ── 5. 토큰과 비용 ──────────────────────────────
def usage_and_cost(client) -> float:
    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        messages=[{"role": "user", "content": "머신러닝을 세 단어로 요약해."}],
    )
    u = response.usage
    dollars = u.input_tokens / 1e6 * 4.00 + u.output_tokens / 1e6 * 20.00  # Opus 5.5 가격 기준
    print(f"입력 {u.input_tokens} 토큰, 출력 {u.output_tokens} 토큰 → 약 ${dollars:.6f}")
    return dollars


# ── 6. 구조화 출력 ──────────────────────────────
class BookInfo(BaseModel):
    title: str
    author: str
    year: int
    genres: list[str]


def structured(client) -> BookInfo:
    response = client.messages.parse(
        model=MODEL,
        max_tokens=16000,
        messages=[
            {
                "role": "user",
                "content": "이 문장에서 책 정보를 뽑아 줘: '이도윤이 2024년에 낸 SF 겸 로봇 소설 '기계는 꿈을 꾸는가'",
            }
        ],
        output_format=BookInfo,  # 이 모양 그대로 받기 (스키마에 맞는 JSON 이 보장돼요)
    )
    book = response.parsed_output  # 이미 BookInfo 객체!
    print(f"제목={book.title!r} 저자={book.author!r} 연도={book.year} 장르={book.genres}")
    return book


# ── 7. effort: 얼마나 깊이 생각할지 ─────────────
def with_effort(client, effort: str) -> str:
    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        output_config={"effort": effort},  # low | medium | high | xhigh | max
        messages=[{"role": "user", "content": "17 × 24 는?"}],
    )
    return text_of(response)


# ── 8. 에러 처리 ────────────────────────────────
def safe_ask(client, text: str) -> str:
    try:
        response = client.messages.create(
            model=MODEL, max_tokens=16000, messages=[{"role": "user", "content": text}]
        )
    except anthropic.AuthenticationError:
        return "API 키가 잘못됐어요. ANTHROPIC_API_KEY 를 확인하세요."
    except anthropic.RateLimitError:
        return "요청이 너무 많아요. 잠시 뒤 다시 시도하세요. (SDK 가 자동으로 2번 재시도한 뒤예요)"
    except anthropic.BadRequestError as e:
        return f"요청 형식이 잘못됐어요: {e.message}"
    except anthropic.APIStatusError as e:
        return f"서버 오류 {e.status_code}. 잠시 뒤 다시 시도하세요."
    except anthropic.APIConnectionError:
        return "인터넷 연결을 확인하세요."
    if response.stop_reason == "refusal":  # 안전 정책으로 거절된 경우
        return "이 요청에는 답할 수 없어요."
    if response.stop_reason == "max_tokens":
        return text_of(response) + " …(잘림: max_tokens 를 늘리세요)"
    return text_of(response)


def main() -> None:
    client = get_client()
    print(mode_label(client))
    title("1. 기본 호출")
    print(basic(client))
    title("2. system")
    print(with_system(client))
    title("3. 대화 이어가기")
    chat = Chat(client)
    print("나: 내 이름은 민수야.\nClaude:", chat.send("내 이름은 민수야."))
    print("나: 내 이름이 뭐라고?\nClaude:", chat.send("내 이름이 뭐라고?"))
    print(f"(지금까지 보낸 메시지 {len(chat.messages)}개 — 매번 전부 다시 보냄)")
    title("4. 스트리밍")
    streaming(client)
    title("5. 토큰과 비용")
    usage_and_cost(client)
    title("6. 구조화 출력")
    structured(client)
    title("7. effort")
    for effort in ["low", "high"]:
        print(f"[{effort}]", with_effort(client, effort)[:80])
    title("8. 에러 처리")
    # 일부러 틀린 키로 불러서 에러가 어떻게 잡히는지 봐요 (인터넷이 없으면 '연결' 에러가 나요)
    broken = anthropic.Anthropic(api_key="sk-ant-wrong-key", max_retries=0, timeout=10)
    print(safe_ask(broken, "안녕"))


if __name__ == "__main__":
    main()
