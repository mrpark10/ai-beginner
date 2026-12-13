"""15장 — LLM 은 어떻게 동작하나: 토큰 · 다음 토큰 확률 · 온도 · 비용.

실행: uv run examples/part4_llm/ch15_how_llm_works.py
(API 키가 없으면 토큰 수는 '대충' 으로 계산돼요)
"""

import numpy as np

from llm import MODEL, get_client, mode_label


def title(text: str) -> None:
    print(f"\n{'=' * 10} {text} {'=' * 10}")


# ── 1. LLM 은 '다음 토큰 확률' 을 계산한다 ──────
title("1. 다음 토큰 확률")
prompt = "오늘 점심 메뉴는"
candidates = ["김치찌개", "돈까스", "라면", "비빔밥", "우주선"]
logits = np.array([3.0, 2.6, 2.2, 2.0, -2.0])  # 모델이 매긴 '점수'


def softmax(z: np.ndarray) -> np.ndarray:
    e = np.exp(z - z.max())
    return e / e.sum()


for word, p in zip(candidates, softmax(logits)):
    print(f"  {prompt} {word:<5} {p:6.1%} {'█' * int(p * 40)}")

# ── 2. 온도(temperature) ───────────────────────
title("2. 온도")
rng = np.random.default_rng(0)
for temp in [0.2, 1.0, 2.0]:
    probs = softmax(logits / temp)
    picks = rng.choice(candidates, size=10, p=probs)
    print(f"온도 {temp}: 1등 확률 {probs[0]:.0%} → 10번 뽑기: {' '.join(picks)}")
print("→ 낮으면 늘 같은 답(정확·일관), 높으면 다양한 답(창의·엉뚱).")
print(
    "  ※ 최신 Claude 모델은 temperature 를 직접 바꿀 수 없어요. 대신 프롬프트와 effort 로 조절해요 (17장)."
)

# ── 3. 자기회귀: 한 토큰씩 이어 붙이기 ─────────
title("3. 한 토큰씩 생성")
table = {
    "나는": {"학생": 0.6, "개발자": 0.4},
    "학생": {"입니다": 0.9, "이다": 0.1},
    "개발자": {"입니다": 0.7, "가 될래요": 0.3},
}
sentence = ["나는"]
while sentence[-1] in table:
    nxt = table[sentence[-1]]
    word = max(nxt, key=nxt.get)  # 가장 확률 높은 것 고르기 (greedy)
    sentence.append(word)
    print("  →", " ".join(sentence))
print("→ LLM 도 똑같아요. 단, 앞의 '모든' 토큰을 보고(어텐션) 수만 개 후보 중에서 골라요.")

# ── 4. 토큰 세기 ────────────────────────────────
title("4. 토큰 세기")
client = get_client()
print(mode_label(client))
for text in ["Hello, world!", "안녕하세요, 세상!", "def add(a, b): return a + b"]:
    count = client.messages.count_tokens(model=MODEL, messages=[{"role": "user", "content": text}])
    print(f"  {count.input_tokens:3d} 토큰 ← {text!r}")
print(
    "→ 진짜 Claude 로 세면 메시지 형식용 토큰도 몇 개 더 붙어요. 한국어는 영어보다 토큰이 많이 드는 편이에요."
)

# ── 5. 비용 계산기 ──────────────────────────────
title("5. 비용 계산")
PRICES = {  # 100만 토큰당 달러 (입력, 출력) — 바뀔 수 있으니 공식 가격표를 확인하세요
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-4-5": (1.00, 5.00),
}


def cost(model: str, input_tokens: int, output_tokens: int) -> float:
    price_in, price_out = PRICES[model]
    return input_tokens / 1_000_000 * price_in + output_tokens / 1_000_000 * price_out


print("질문 1,000 토큰 + 답변 500 토큰을 하루 1,000번 부르면 (하루 / 한 달):")
for model in PRICES:
    day = cost(model, 1000, 500) * 1000
    print(f"  {model:<18} ${day:7.2f} / ${day * 30:8.2f}")
print("→ 출력 토큰이 입력보다 5배 비싸요. '짧게 답해' 가 곧 절약이에요.")

# ── 6. 컨텍스트 윈도우 ──────────────────────────
title("6. 컨텍스트 윈도우")
print("모델이 한 번에 볼 수 있는 토큰 양 = 컨텍스트 윈도우 (최신 Claude 는 최대 100만 토큰).")
print("API 는 '기억' 이 없어서 대화를 이어가려면 이전 대화를 매번 다시 보내요 (17장).")
print("→ 대화가 길어질수록 매 요청의 입력 토큰(=비용)이 커져요.")
