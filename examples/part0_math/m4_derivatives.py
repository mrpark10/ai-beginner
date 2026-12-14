"""M4 — 미분: '조금 움직이면 얼마나 바뀌나'.

수치 미분으로 기울기를 재 보고, 편미분 · 그래디언트 · 경사하강법 · 연쇄법칙을 거쳐
PyTorch 의 자동 미분(autograd)과 답을 맞춰 봅니다. (8장 학습, 11장 역전파의 바탕)
실행: uv run examples/part0_math/m4_derivatives.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib.pyplot as plt
import numpy as np
import torch

from common import OUTPUTS, setup_korean_font, title

setup_korean_font()

# ── 1. 평균 변화율 → 순간 변화율 ──────────────────
title("1. 기울기를 '재기'")


def f(x):
    return x**2


x0 = 3.0
for h in [1.0, 0.1, 0.01, 0.0001]:
    slope = (f(x0 + h) - f(x0)) / h
    print(f"h = {h:<7} → (f(3+h) - f(3)) / h = {slope:.4f}")
print("→ h 를 0 에 가깝게 하면 6 으로 다가가요. 이 값이 'x=3 에서의 미분값 f'(3)'.")
print("  공식: (x²)' = 2x → 2×3 = 6 ✔")

# ── 2. 자주 쓰는 미분 공식 확인 ───────────────────
title("2. 공식 vs 수치 미분")


def numeric_grad(fn, x, h=1e-5):
    return (fn(x + h) - fn(x - h)) / (2 * h)  # 양쪽에서 재면 더 정확


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


checks = [
    ("x³", lambda x: x**3, lambda x: 3 * x**2),
    ("e^x", np.exp, np.exp),
    ("ln x", np.log, lambda x: 1 / x),
    ("σ(x)", sigmoid, lambda x: sigmoid(x) * (1 - sigmoid(x))),
]
for name, fn, formula in checks:
    print(f"{name:<5} x=2 → 수치 {numeric_grad(fn, 2.0):.5f} | 공식 {formula(2.0):.5f}")

# ── 3. 편미분과 그래디언트 ────────────────────────
title("3. 변수가 여러 개면: 편미분 → 그래디언트")


def loss2(w, b):  # 산 모양 대신 '그릇' 모양: 최저점 (2, -1)
    return (w - 2) ** 2 + 3 * (b + 1) ** 2


w, b = 0.0, 0.0
dw = (loss2(w + 1e-5, b) - loss2(w - 1e-5, b)) / 2e-5
db = (loss2(w, b + 1e-5) - loss2(w, b - 1e-5)) / 2e-5
print(f"(w, b) = (0, 0) 에서 ∂L/∂w = {dw:.3f}, ∂L/∂b = {db:.3f}")
print(f"그래디언트 ∇L = ({dw:.1f}, {db:.1f}) → '가장 가파르게 올라가는 방향'")
print("→ 손실을 줄이려면 그 '반대 방향' 으로 가면 돼요 = 경사하강법")

# ── 4. 경사하강법: 학습률 비교 ────────────────────
title("4. 경사하강법 — 학습률(lr)이 중요")


def descend(lr, steps=30, start=-4.0):
    x = start
    path = [x]
    for _ in range(steps):
        grad = 2 * (x - 1)  # L(x) = (x - 1)² 의 미분
        x = x - lr * grad
        path.append(x)
    return np.array(path)


paths = {}
for lr in [0.01, 0.1, 0.9, 1.1]:
    p = descend(lr)
    paths[lr] = p
    first = " → ".join(f"{v:.2f}" for v in p[:5])
    print(f"lr={lr:<4} 처음 5걸음: {first} ... 30걸음 뒤 x = {p[-1]:.3f}")
print("→ 너무 작으면 느리고(0.01), 적당하면 도착(0.1), 크면 왔다갔다(0.9), 너무 크면 발산(1.1)!")

# ── 5. 연쇄법칙: 겹친 함수의 미분 ──────────────────
title("5. 연쇄법칙 (chain rule)")
# y = σ(w·x + b), 손실 L = (y - 정답)²
x_in, target = 2.0, 1.0
w_, b_ = 0.5, -0.5
z = w_ * x_in + b_
y = sigmoid(z)
L = (y - target) ** 2
dL_dy = 2 * (y - target)
dy_dz = y * (1 - y)
dz_dw = x_in
dL_dw = dL_dy * dy_dz * dz_dw  # 바깥부터 차례로 곱하기
print(f"z = {z}, y = σ(z) = {y:.4f}, L = {L:.4f}")
print(f"∂L/∂w = ∂L/∂y × ∂y/∂z × ∂z/∂w = {dL_dy:.4f} × {dy_dz:.4f} × {dz_dw} = {dL_dw:.5f}")
print("→ 이걸 층마다 거꾸로 반복하는 게 '역전파(backpropagation)' 예요. (11장)")

# ── 6. PyTorch 자동 미분과 비교 ───────────────────
title("6. PyTorch autograd 로 검산")
wt = torch.tensor(0.5, requires_grad=True)
bt = torch.tensor(-0.5, requires_grad=True)
yt = torch.sigmoid(wt * x_in + bt)
Lt = (yt - target) ** 2
Lt.backward()
print(f"PyTorch: ∂L/∂w = {wt.grad.item():.5f}, ∂L/∂b = {bt.grad.item():.5f}")
print(f"손으로  : ∂L/∂w = {dL_dw:.5f}, ∂L/∂b = {dL_dy * dy_dz:.5f}")
print("→ 똑같죠? PyTorch 는 연쇄법칙을 대신 해 주는 계산기예요. (12장)")

# ── 7. 그래프 ───────────────────────────────────
title("7. 그래프 저장")
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
xs = np.linspace(-1, 5, 100)
axes[0].plot(xs, xs**2, label="f(x) = x²")
axes[0].plot(xs, 6 * (xs - 3) + 9, "--", label="x=3 의 접선 (기울기 6)")
axes[0].scatter([3], [9], color="red", zorder=3)
axes[0].set_ylim(-5, 25)
axes[0].legend()
axes[0].set_title("미분 = 접선의 기울기")
grid = np.linspace(-5, 7, 200)
axes[1].plot(grid, (grid - 1) ** 2, color="lightgray")
for lr, color in [(0.1, "tab:green"), (0.9, "tab:orange")]:
    p = paths[lr][:12]
    axes[1].plot(p, (p - 1) ** 2, "o-", ms=4, color=color, label=f"lr={lr}")
axes[1].legend()
axes[1].set_title("경사하강법: 손실 (x-1)² 의 바닥 찾기")
fig.tight_layout()
out = OUTPUTS / "m4_derivatives.png"
fig.savefig(out, dpi=110)
print("저장:", out.relative_to(OUTPUTS.parent))
