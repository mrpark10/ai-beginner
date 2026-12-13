"""4장 — NumPy: 숫자 덩어리를 한 번에 계산하기.

AI 의 데이터(이미지·문장·표)는 결국 '숫자 배열' 이에요.
실행: uv run examples/part1_python/ch04_numpy.py
"""

import time

import numpy as np


def title(text: str) -> None:
    print(f"\n{'=' * 10} {text} {'=' * 10}")


# ── 1. 배열 만들기 ──────────────────────────────
title("1. 배열 만들기")
a = np.array([1, 2, 3, 4])
m = np.array([[1, 2, 3], [4, 5, 6]])
print("a:", a, "shape:", a.shape, "dtype:", a.dtype)
print("m:\n", m, "\nshape:", m.shape, "ndim:", m.ndim)  # (2, 3) = 2행 3열
print("zeros:", np.zeros(3), "ones:", np.ones((2, 2)).tolist())
print("arange:", np.arange(0, 10, 2), "linspace:", np.linspace(0, 1, 5))
rng = np.random.default_rng(0)  # 시드 고정 = 매번 같은 난수
print("random:", rng.random(3).round(2), "정규분포:", rng.normal(0, 1, 3).round(2))

# ── 2. 벡터화: for 없이 한 번에 ─────────────────
title("2. 벡터화")
prices = np.array([12000, 15000, 9000])
print("10% 할인:", prices * 0.9)  # 원소 하나하나에 곱하기
print(
    "합계:", prices.sum(), "평균:", prices.mean(), "최대:", prices.max(), "위치:", prices.argmax()
)

big = rng.random(1_000_000)
t = time.perf_counter()
total = 0.0
for v in big:
    total += v * 2
loop_time = time.perf_counter() - t
t = time.perf_counter()
total2 = (big * 2).sum()
vec_time = time.perf_counter() - t
print(
    f"for 문 {loop_time * 1000:.0f}ms vs 벡터화 {vec_time * 1000:.1f}ms → 약 {loop_time / vec_time:.0f}배 빠름"
)

# ── 3. 인덱싱 · 슬라이싱 · 불리언 마스크 ───────
title("3. 인덱싱")
scores = np.array([[90, 75, 88], [60, 95, 70], [85, 80, 92]])  # 학생 3명 × 과목 3개
print("1번 학생:", scores[1])
print("2번 과목(모든 학생):", scores[:, 2])
print("90 이상인 점수:", scores[scores >= 90])  # 조건으로 골라내기
print("학생별 평균(axis=1):", scores.mean(axis=1).round(1))
print("과목별 평균(axis=0):", scores.mean(axis=0).round(1))

# ── 4. 모양 바꾸기 ──────────────────────────────
title("4. reshape")
img = np.arange(12)
print(img.reshape(3, 4))
print("-1 = 알아서 계산:", img.reshape(2, -1).shape)
print("전치(T):", m.T.shape)

# ── 5. 브로드캐스팅 ─────────────────────────────
title("5. 브로드캐스팅")
# (3,3) 점수에서 과목별 평균 (3,) 을 빼기 → 모양이 자동으로 늘어나 맞춰져요
centered = scores - scores.mean(axis=0)
print(centered.round(1))

# ── 6. 행렬곱: 신경망의 핵심 연산 ───────────────
title("6. 행렬곱 (@)")
x = np.array([1.0, 2.0])  # 입력 2개
W = np.array([[0.5, -1.0, 0.2], [0.3, 0.8, -0.5]])  # 2 → 3 으로 바꾸는 가중치
b = np.array([0.1, 0.0, -0.1])
print("x @ W + b =", (x @ W + b).round(2), "← 이게 신경망 '층' 하나의 계산이에요 (11장)")

# ── 7. 코사인 유사도 미리보기 (14·19장) ────────
title("7. 벡터 사이의 거리")
u = np.array([1.0, 1.0, 0.0])
v = np.array([1.0, 0.9, 0.1])
w = np.array([0.0, 0.1, 1.0])


def cosine(p: np.ndarray, q: np.ndarray) -> float:
    return float(p @ q / (np.linalg.norm(p) * np.linalg.norm(q)))


print(f"u·v 유사도 {cosine(u, v):.3f} (비슷)  u·w 유사도 {cosine(u, w):.3f} (다름)")
