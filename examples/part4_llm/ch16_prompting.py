"""16장 — 프롬프트 엔지니어링: 같은 모델, 다른 질문 → 다른 결과.

각 기법마다 '나쁜 프롬프트' 와 '좋은 프롬프트' 를 나란히 보여 줘요.
실행: uv run examples/part4_llm/ch16_prompting.py
"""

from llm import MODEL, get_client, mode_label, text_of

client = get_client()


def ask(prompt: str, system: str | None = None) -> str:
    kwargs = {"system": system} if system else {}
    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        messages=[{"role": "user", "content": prompt}],
        **kwargs,
    )
    return text_of(response)


def show(name: str, prompt: str, system: str | None = None) -> None:
    print(f"\n── {name} " + "─" * 30)
    if system:
        print(f"[system]\n{system}")
    print(f"[prompt]\n{prompt}")
    print(f"[answer]\n{ask(prompt, system)}")


print(mode_label(client))

# 1. 구체적으로 ─────────────────────────────────
show("1-나쁨: 막연함", "책 추천해줘")
show(
    "1-좋음: 구체적",
    "고등학교 2학년이 겨울방학에 읽을 SF 소설 3권을 추천해줘.\n"
    "- 각 책마다 제목, 한 줄 소개, 추천 이유를 써 줘\n"
    "- 300쪽 이하로\n"
    "- 실제로 있는 책만, 모르면 모른다고 해 줘",
)

# 2. 역할 + 맥락 (system) ────────────────────────
show(
    "2. system 으로 역할 주기",
    "연체하면 어떻게 돼요?",
    system="너는 별빛고등학교 도서관 사서 도우미야. 학생에게 존댓말로 두세 문장 안에 답해. "
    "도서관 규칙을 모르면 지어내지 말고 '사서 선생님께 확인해 주세요' 라고 해.",
)

# 3. 예시 보여 주기 (few-shot) ──────────────────
show(
    "3. few-shot",
    "다음 리뷰의 감정을 '긍정', '부정', '중립' 중 하나로만 답해.\n\n"
    "리뷰: 배송이 빨라서 좋았어요 → 긍정\n"
    "리뷰: 생각보다 내용이 얇네요 → 부정\n"
    "리뷰: 그냥 평범한 책이에요 → 중립\n"
    "리뷰: 밤새 읽었어요, 다음 권도 살래요 →",
)

# 4. XML 태그로 구역 나누기 ──────────────────────
review = "주인공이 너무 답답했지만 결말은 감동적이었다. 번역이 어색한 부분이 많았다."
show(
    "4. XML 태그",
    f"<review>\n{review}\n</review>\n\n"
    "<review> 안의 독자 리뷰를 읽고 <instructions>를 따라.\n"
    "<instructions>\n1. 좋았던 점과 아쉬운 점을 나눠 정리\n2. 별점(1~5)을 추측\n</instructions>",
)

# 5. 단계적으로 생각하게 하기 ───────────────────
show(
    "5. 단계적 사고",
    "도서관은 학생 1명에게 최대 5권, 14일간 빌려준다. 민수는 3월 2일에 3권, 3월 10일에 2권을 빌렸다.\n"
    "3월 12일에 1권을 더 빌릴 수 있을까? 계산 과정을 단계별로 보여 준 다음 마지막 줄에 '답: 예/아니오' 로 써.",
)

# 6. 출력 형식 정하기 ───────────────────────────
show(
    "6. 출력 형식(JSON)",
    "아래 문장에서 책 정보를 뽑아 JSON 으로만 답해. 키는 title, author, year.\n"
    "문장: 2022년에 이도윤 작가가 쓴 '화성 정원사'를 읽었다.",
)
print("\n※ JSON 을 '확실하게' 받으려면 17장의 구조화 출력(messages.parse)을 쓰세요.")
