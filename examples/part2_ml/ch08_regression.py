"""8장 — 회귀: '숫자' 를 예측하기.

1) 경사하강법을 NumPy 로 직접 구현해 직선 y = wx + b 를 찾고
2) 같은 일을 scikit-learn 한 줄로 하고
3) 진짜 데이터(당뇨병 진행도)에 적용해 봅니다.
실행: uv run examples/part2_ml/ch08_regression.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import load_diabetes
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

from common import OUTPUTS, setup_korean_font, title

setup_korean_font()
rng = np.random.default_rng(0)

# ── 1. 가짜 데이터: 공부 시간 → 점수 ────────────
title("1. 데이터")
hours = rng.uniform(0, 10, 50)
score = 5 * hours + 40 + rng.normal(0, 5, 50)  # 진짜 규칙: w=5, b=40 (+잡음)
print("공부 시간 앞 5개:", hours[:5].round(1))
print("점수 앞 5개   :", score[:5].round(1))

# ── 2. 경사하강법 직접 구현 ─────────────────────
title("2. 경사하강법 (직접 구현)")
w, b = 0.0, 0.0  # 아무것도 모르는 상태에서 시작
lr = 0.01  # 학습률: 한 번에 얼마나 움직일지
history = []
for step in range(2001):
    pred = w * hours + b
    error = pred - score
    loss = (error**2).mean()  # MSE: 틀린 정도의 제곱 평균
    # 손실을 w, b 로 미분한 값(기울기) — '어느 쪽으로 가야 손실이 줄어드나'
    grad_w = 2 * (error * hours).mean()
    grad_b = 2 * error.mean()
    w -= lr * grad_w  # 기울기 반대 방향으로 한 걸음
    b -= lr * grad_b
    history.append(loss)
    if step % 400 == 0:
        print(f"step {step:4d} | loss {loss:8.2f} | w {w:.2f} b {b:.2f}")
print(f"찾은 규칙: 점수 ≈ {w:.2f} × 시간 + {b:.2f}  (진짜: 5 × 시간 + 40)")

fig, axes = plt.subplots(1, 2, figsize=(10, 4))
axes[0].plot(history)
axes[0].set_yscale("log")
axes[0].set_title("손실이 줄어드는 모습")
axes[0].set_xlabel("step")
axes[1].scatter(hours, score, s=12)
xs = np.linspace(0, 10, 2)
axes[1].plot(xs, w * xs + b, color="red", label="찾은 직선")
axes[1].set_title("공부 시간 → 점수")
axes[1].legend()
fig.tight_layout()
fig.savefig(OUTPUTS / "ch08_gradient_descent.png", dpi=120)
print("저장: outputs/ch08_gradient_descent.png")

# ── 3. scikit-learn 으로 한 줄 ──────────────────
title("3. scikit-learn")
lin = LinearRegression().fit(hours.reshape(-1, 1), score)  # X 는 항상 2차원 (샘플 수, 특징 수)
print(f"sklearn: w={lin.coef_[0]:.2f}, b={lin.intercept_:.2f}")
print("8시간 공부하면?", lin.predict([[8]]).round(1))

# ── 4. 진짜 데이터: 당뇨병 진행도 ───────────────
title("4. 당뇨병 데이터 (특징 10개)")
X, y = load_diabetes(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model = LinearRegression().fit(X_train, y_train)
pred = model.predict(X_test)
print(f"MAE  {mean_absolute_error(y_test, pred):.1f}  ← 평균적으로 이만큼 틀림")
print(f"RMSE {mean_squared_error(y_test, pred) ** 0.5:.1f}")
print(f"R²   {r2_score(y_test, pred):.3f}  ← 1 에 가까울수록 좋음 (0 = 평균만 찍은 수준)")
baseline = np.full_like(y_test, y_train.mean())
print(f"비교: 항상 평균만 말하는 모델의 MAE {mean_absolute_error(y_test, baseline):.1f}")
