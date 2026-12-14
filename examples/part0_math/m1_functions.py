"""M1 — 함수와 그래프: AI 수학의 첫걸음.

함수 = '넣으면 나오는 기계'. 직선 · 지수 · 로그 · 시그모이드 · Σ(시그마) 를
숫자로 직접 넣어 보고 그래프로 그려 봅니다.
실행: uv run examples/part0_math/m1_functions.py
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib.pyplot as plt
import numpy as np

from common import OUTPUTS, setup_korean_font, title

setup_korean_font()


# ── 1. 함수 = 넣으면 나오는 기계 ─────────────────
title("1. 함수는 기계")


def price(books: int) -> int:
    """책 n권 사면 얼마? (권당 12000원 + 배송비 3000원)"""
    return 12000 * books + 3000


for n in [1, 2, 3]:
    print(f"price({n}) = {price(n):,}원")
print("→ 수학의 f(x) = 12000x + 3000 과 파이썬의 def price(x) 는 같은 거예요.")

# ── 2. 일차함수와 기울기 ─────────────────────────
title("2. 일차함수 y = wx + b 와 기울기")
w, b = 5, 40  # 8장 '공부 시간 → 점수' 의 진짜 규칙
for hours in [0, 1, 2, 3]:
    print(f"공부 {hours}시간 → 점수 {w * hours + b}")
print(f"x 가 1 늘 때마다 y 는 {w} 늘어요 → 이게 '기울기(w)'. x=0 일 때 값 {b} 이 '절편(b)'.")

# ── 3. 지수함수: 곱하기가 반복될 때 ──────────────
title("3. 지수함수 2^x, e^x")
for x in range(0, 11, 2):
    print(f"2^{x:<2} = {2**x:>5}")
print(f"e = {math.e:.5f}  (AI 에서 가장 많이 쓰는 밑)")
print(f"e^1 = {math.exp(1):.3f}, e^5 = {math.exp(5):.1f}, e^-5 = {math.exp(-5):.4f}")
print("→ 지수는 '조금만 커져도 폭발', 음수면 0 에 붙어요. (15장 소프트맥스가 이걸 써요)")

# ── 4. 로그: 지수를 거꾸로 ───────────────────────
title("4. 로그 = '몇 번 곱했나?'")
print(f"log2(1024) = {math.log2(1024):.0f}   ← 2를 10번 곱하면 1024")
print(f"log10(1,000,000) = {math.log10(1_000_000):.0f}")
print(f"ln(e^3) = {math.log(math.exp(3)):.0f}   (ln = 밑이 e 인 로그, 파이썬 math.log)")
print("\n로그는 '큰 수를 작게 접어 주는' 도구예요:")
for p in [0.9, 0.5, 0.1, 0.01, 0.001]:
    print(f"  확률 {p:<6} → -log(p) = {-math.log(p):.2f}")
print("→ 정답 확률이 작을수록 -log 가 커져요. 이게 분류 손실(교차 엔트로피)의 정체! (M6)")

# ── 5. 시그모이드: 아무 숫자 → 0~1 ───────────────
title("5. 시그모이드 σ(z) = 1 / (1 + e^-z)")


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


for z in [-6, -2, 0, 2, 6]:
    print(f"σ({z:>2}) = {sigmoid(z):.3f}")
print("→ 아주 작은 수는 0 쪽, 아주 큰 수는 1 쪽, 0 은 딱 0.5. 그래서 '확률' 로 읽어요. (9장)")

# ── 6. Σ(시그마) = for 문으로 더하기 ─────────────
title("6. Σ 기호는 for 문")
scores = [80, 90, 70, 100]
total = 0
for s in scores:  # Σ s_i  (i = 1..4)
    total += s
print(f"Σ score = {total}, 평균 = (1/n) Σ score = {total / len(scores)}")
print(f"NumPy 로 한 줄: np.sum = {np.sum(scores)}, np.mean = {np.mean(scores)}")

# ── 7. 그래프로 한눈에 ───────────────────────────
title("7. 그래프 저장")
x = np.linspace(-6, 6, 200)
fig, axes = plt.subplots(1, 4, figsize=(15, 3.4))
axes[0].plot(x, 5 * x + 40)
axes[0].set_title("일차함수 y = 5x + 40")
axes[1].plot(x, np.exp(x), color="tab:orange")
axes[1].set_title("지수 y = e^x")
xp = np.linspace(0.01, 6, 200)
axes[2].plot(xp, np.log(xp), color="tab:green")
axes[2].set_title("로그 y = ln x")
axes[3].plot(x, sigmoid(x), color="tab:red")
axes[3].set_title("시그모이드 (0~1)")
for ax in axes:
    ax.axhline(0, color="gray", lw=0.5)
    ax.axvline(0, color="gray", lw=0.5)
    ax.grid(alpha=0.3)
fig.tight_layout()
out = OUTPUTS / "m1_functions.png"
fig.savefig(out, dpi=110)
print("저장:", out.relative_to(OUTPUTS.parent))
