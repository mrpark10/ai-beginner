"""M5 — 확률: AI 는 '정답' 이 아니라 '가능성' 을 말해요.

시뮬레이션으로 확률을 재고, 진짜 대출 데이터로 조건부 확률을 구하고,
베이즈 정리 · 소프트맥스 · 온도 · 샘플링까지 봅니다. (9장 분류, 15장 LLM 의 바탕)
실행: uv run examples/part0_math/m5_probability.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

from common import DATA, title

rng = np.random.default_rng(42)

# ── 1. 확률 = 많이 해 보면 나오는 비율 ──────────────
title("1. 주사위를 많이 던지면")
for n in [10, 100, 10_000]:
    rolls = rng.integers(1, 7, size=n)
    print(f"{n:>6}번 던져서 6 이 나온 비율 = {(rolls == 6).mean():.3f}   (이론값 1/6 = 0.167)")
print("→ 많이 할수록 이론값에 가까워져요 (큰 수의 법칙). 데이터가 많아야 하는 이유!")

# ── 2. 진짜 데이터에서 확률 구하기 ─────────────────
title("2. 대출 데이터: P(연체)")
loans = pd.read_csv(DATA / "loans.csv", parse_dates=["date"])
p_late = loans["late"].mean()
print(f"대출 {len(loans)}건 중 연체 {loans['late'].sum()}건 → P(연체) = {p_late:.3f}")

# ── 3. 조건부 확률 P(A | B) ───────────────────────
title("3. 조건부 확률: '~일 때' 의 확률")
exam = loans["date"].dt.month.isin([6, 12])
p_late_exam = loans.loc[exam, "late"].mean()
p_late_normal = loans.loc[~exam, "late"].mean()
print(f"P(연체 | 시험 기간 6·12월) = {p_late_exam:.3f}")
print(f"P(연체 | 그 외 달)         = {p_late_normal:.3f}")
for g in [1, 2, 3]:
    print(f"P(연체 | {g}학년) = {loans.loc[loans['grade'] == g, 'late'].mean():.3f}")
print("→ 조건을 알면 확률이 달라져요. 9장 모델은 이런 '조건 → 확률' 을 배우는 거예요.")

# ── 4. 베이즈 정리: 거꾸로 생각하기 ─────────────────
title("4. 베이즈 정리 — 스팸 필터")
p_spam = 0.2  # 전체 메일 중 스팸 20%
p_word_spam = 0.6  # 스팸에 '무료' 가 들어 있을 확률
p_word_ham = 0.05  # 정상 메일에 '무료' 가 들어 있을 확률
p_word = p_word_spam * p_spam + p_word_ham * (1 - p_spam)
p_spam_word = p_word_spam * p_spam / p_word
print(
    f"P(스팸 | '무료' 포함) = P(무료|스팸)·P(스팸) / P(무료) = "
    f"{p_word_spam}×{p_spam} / {p_word:.2f} = {p_spam_word:.3f}"
)
print("\n시뮬레이션으로 확인 (메일 10만 통):")
is_spam = rng.random(100_000) < p_spam
has_word = np.where(is_spam, rng.random(100_000) < p_word_spam, rng.random(100_000) < p_word_ham)
print(f"'무료' 가 든 메일 중 진짜 스팸 비율 = {is_spam[has_word].mean():.3f}")

# ── 5. 소프트맥스: 점수 → 확률 ─────────────────────
title("5. 소프트맥스 — 점수를 확률로")


def softmax(scores, temperature=1.0):
    z = np.array(scores) / temperature
    e = np.exp(z - z.max())  # 큰 수 폭발 방지(빼도 결과는 같아요)
    return e / e.sum()


words = ["책", "고양이", "우주", "밥"]
logits = [2.0, 1.0, 0.5, -1.0]  # 모델이 매긴 점수 ('나는 오늘 ___ 을 읽었다')
p = softmax(logits)
for w, s, pr in zip(words, logits, p):
    print(f"{w:<4} 점수 {s:>4} → 확률 {pr:.3f}")
print(f"합계 = {p.sum():.3f}  ← 확률이니까 항상 1")

# ── 6. 온도(temperature) ──────────────────────────
title("6. 온도가 바꾸는 것")
for t in [0.5, 1.0, 2.0]:
    print(f"T={t}: " + "  ".join(f"{w} {x:.2f}" for w, x in zip(words, softmax(logits, t))))
print("→ 낮으면 1등에 몰빵(정확·단조), 높으면 고르게(다양·엉뚱). 15장 '다음 토큰 고르기'.")

# ── 7. 샘플링: 확률대로 뽑기 ───────────────────────
title("7. 확률대로 1000번 뽑기")
picks = rng.choice(words, size=1000, p=p)
for w in words:
    print(f"{w:<4} {np.mean(picks == w):.3f}  (확률 {p[words.index(w)]:.3f})")
print("→ 같은 질문에도 LLM 답이 매번 조금씩 다른 이유예요.")

# ── 8. 기댓값: 평균적으로 얼마? ─────────────────────
title("8. 기댓값")
fee_if_late = 500 * 7  # 연체하면 하루 500원 × 평균 7일이라고 가정
expected = p_late * fee_if_late
print(
    f"한 번 빌릴 때 연체료 기댓값 = P(연체) × 연체료 = {p_late:.3f} × {fee_if_late} = {expected:.0f}원"
)
print("→ 23장 AX 에서 '이 자동화가 평균적으로 얼마를 아껴 주나' 계산할 때 같은 방법을 써요.")
