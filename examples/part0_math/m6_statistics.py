"""M6 — 통계와 정보: 데이터를 요약하고, '틀린 정도' 를 재는 법.

평균 · 중앙값 · 분산 · 표준편차 → 표준화 → 정규분포 → 상관 → 엔트로피 · 교차 엔트로피.
(5장 Pandas, 10장 스케일링, 9·11장 손실 함수의 바탕)
실행: uv run examples/part0_math/m6_statistics.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

from common import DATA, title

rng = np.random.default_rng(0)
books = pd.read_csv(DATA / "books.csv")
loans = pd.read_csv(DATA / "loans.csv")

# ── 1. 대푯값: 평균 vs 중앙값 ──────────────────────
title("1. 평균과 중앙값")
pages = books["pages"]
print(f"책 쪽수 평균 = {pages.mean():.1f}, 중앙값 = {pages.median():.1f}")
allowance = np.array([3, 4, 4, 5, 5, 5, 6, 100])  # 만원 단위, 한 명만 부자
print(f"용돈 평균 = {allowance.mean():.1f}만원, 중앙값 = {np.median(allowance):.1f}만원")
print("→ 튀는 값(이상치) 하나에 평균은 크게 흔들리고 중앙값은 버텨요.")

# ── 2. 퍼진 정도: 분산 · 표준편차 ───────────────────
title("2. 분산과 표준편차")
a = np.array([70, 70, 70, 70])
b = np.array([40, 60, 80, 100])
for name, arr in [("A반", a), ("B반", b)]:
    dev = arr - arr.mean()
    print(
        f"{name} 점수 {arr} 평균 {arr.mean():.0f} | 편차 {dev} | "
        f"분산 {np.mean(dev**2):.0f} | 표준편차 {arr.std():.1f}"
    )
print("→ 표준편차 = '평균에서 보통 얼마나 떨어져 있나'.")

# ── 3. 표준화(z-점수): 단위가 다른 걸 비교 ───────────
title("3. 표준화 z = (x - 평균) / 표준편차")
z_pages = (pages - pages.mean()) / pages.std(ddof=0)
z_rating = (books["rating"] - books["rating"].mean()) / books["rating"].std(ddof=0)
row = books.iloc[1]
print(
    f"'{row['title']}': 쪽수 {row['pages']} → z {z_pages.iloc[1]:+.2f}, "
    f"평점 {row['rating']} → z {z_rating.iloc[1]:+.2f}"
)
print(
    "→ '쪽수 428' 과 '평점 4.7' 은 단위가 달라 못 비교하지만, z 로 바꾸면 '평균보다 얼마나 위?' 로 비교돼요."
)
print("  10장 StandardScaler 가 바로 이것!")

# ── 4. 정규분포: 종 모양 ──────────────────────────
title("4. 정규분포와 68-95 규칙")
heights = rng.normal(loc=170, scale=6, size=100_000)  # 평균 170, 표준편차 6
within1 = np.mean(np.abs(heights - 170) < 6)
within2 = np.mean(np.abs(heights - 170) < 12)
print(f"평균 ±1σ(164~176) 안: {within1:.3f}   ±2σ(158~182) 안: {within2:.3f}")
print("→ 약 68% / 95%. 신경망의 처음 가중치도 보통 이런 정규분포에서 뽑아요.")

# ── 5. 상관계수: 같이 움직이나? ─────────────────────
title("5. 상관계수 (-1 ~ +1)")
merged = loans.merge(books[["id", "pages"]], left_on="book_id", right_on="id")
r = merged[["pages", "late"]].corr().iloc[0, 1]
r2 = merged[["grade", "late"]].corr().iloc[0, 1]
r3 = books[["year", "rating"]].corr().iloc[0, 1]
print(f"corr(쪽수, 연체) = {r:+.3f}")
print(f"corr(학년, 연체) = {r2:+.3f}")
print(f"corr(출판연도, 평점) = {r3:+.3f}")
print("→ +면 같이 커지고, -면 반대로, 0 근처면 별 관계 없음.")
print("  ⚠️ 상관 ≠ 인과: '두꺼워서 늦는다' 인지, 다른 이유가 같이 있는지는 따로 따져야 해요.")

# ── 6. 엔트로피: 얼마나 '불확실' 한가 ────────────────
title("6. 엔트로피 H = -Σ p·log2(p)")


def entropy(p):
    p = np.array(p, dtype=float)
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum()) + 0.0  # -0.0 을 0.0 으로


for name, dist in [
    ("동전(반반)", [0.5, 0.5]),
    ("찌그러진 동전(9:1)", [0.9, 0.1]),
    ("항상 앞면", [1.0, 0.0]),
    ("주사위", [1 / 6] * 6),
]:
    print(f"{name:<14} H = {entropy(dist):.3f} 비트")
print("→ 결과를 예측하기 어려울수록 큼. '놀람의 평균' 이라고 생각하면 돼요.")

# ── 7. 교차 엔트로피: 분류 손실의 정체 ───────────────
title("7. 교차 엔트로피 = -log(정답에 준 확률)")
classes = ["고양이", "개", "새"]
answer = 0  # 정답: 고양이
for name, pred in [
    ("자신 있게 맞힘", [0.9, 0.05, 0.05]),
    ("애매하게 맞힘", [0.5, 0.3, 0.2]),
    ("자신 있게 틀림", [0.05, 0.9, 0.05]),
]:
    loss = -np.log(pred[answer])
    print(f"{name:<10} 정답 확률 {pred[answer]:.2f} → 손실 {loss:.3f}")
print("→ 틀리면서 자신만만하면 손실이 폭발! 그래서 모델이 '모르면 겸손하게' 배워요.")
print("  9장 로지스틱 회귀, 11장 BCE, 13장 nn.CrossEntropyLoss, 15장 LLM 학습 모두 이 식이에요.")

# ── 8. 평균 손실 두 가지: MSE vs MAE ─────────────────
title("8. 회귀 손실: MSE vs MAE")
true = np.array([10, 20, 30, 40])
pred1 = np.array([12, 18, 33, 37])  # 조금씩 틀림
pred2 = np.array([10, 20, 30, 52])  # 하나만 크게 틀림
for name, pr in [("조금씩", pred1), ("하나 크게", pred2)]:
    err = pr - true
    print(f"{name:<6} 오차 {err} → MSE {np.mean(err**2):.1f}, MAE {np.mean(np.abs(err)):.1f}")
print("→ MSE 는 제곱이라 '크게 틀린 것' 을 훨씬 무겁게 벌줘요. (8장)")
