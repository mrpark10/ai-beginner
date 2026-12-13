"""11장 — 신경망의 원리: NumPy 만으로 XOR 문제 풀기.

XOR = 두 입력이 '다를 때만' 1. 직선 하나로는 못 가르는 유명한 문제예요.
층을 두 개 쌓고, 순전파 → 손실 → 역전파 → 가중치 수정 을 직접 구현합니다.
실행: uv run examples/part3_dl/ch11_neural_net_numpy.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np

from common import title

X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
y = np.array([[0], [1], [1], [0]], dtype=float)


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


# ── 1. 뉴런 하나로는 안 된다 ─────────────────────
title("1. 뉴런 하나 (층 1개)")
rng = np.random.default_rng(0)
w = rng.normal(size=(2, 1))
b = np.zeros((1, 1))
for _ in range(5000):
    out = sigmoid(X @ w + b)
    grad = out - y  # 시그모이드 + 이진 교차 엔트로피의 기울기는 이렇게 간단해져요
    w -= 0.5 * X.T @ grad / len(X)
    b -= 0.5 * grad.mean(axis=0, keepdims=True)
print("예측:", sigmoid(X @ w + b).ravel().round(2), "정답:", y.ravel())
print("→ 전부 0.5 근처. 직선 하나로는 XOR 을 못 가릅니다.")

# ── 2. 층 2개 신경망 ────────────────────────────
title("2. 층 2개 (은닉층 4개 뉴런)")
rng = np.random.default_rng(1)
W1 = rng.normal(size=(2, 4))  # 입력 2 → 은닉 4
b1 = np.zeros((1, 4))
W2 = rng.normal(size=(4, 1))  # 은닉 4 → 출력 1
b2 = np.zeros((1, 1))
lr = 1.0

for epoch in range(5001):
    # 순전파: 앞으로 계산
    h = np.tanh(X @ W1 + b1)  # 은닉층 (활성화 함수 tanh)
    out = sigmoid(h @ W2 + b2)  # 출력층 (0~1 확률)

    # 손실: 이진 교차 엔트로피
    eps = 1e-9
    loss = -np.mean(y * np.log(out + eps) + (1 - y) * np.log(1 - out + eps))

    # 역전파: 뒤에서부터 '누구 탓인지' 나눠 갖기 (연쇄 법칙)
    d_out = (out - y) / len(X)  # 출력층의 오차
    dW2 = h.T @ d_out
    db2 = d_out.sum(axis=0, keepdims=True)
    d_h = (d_out @ W2.T) * (1 - h**2)  # tanh 의 미분 = 1 - tanh²
    dW1 = X.T @ d_h
    db1 = d_h.sum(axis=0, keepdims=True)

    # 경사하강: 기울기 반대로 한 걸음
    W1 -= lr * dW1
    b1 -= lr * db1
    W2 -= lr * dW2
    b2 -= lr * db2

    if epoch % 1000 == 0:
        print(f"epoch {epoch:4d} | loss {loss:.4f} | 예측 {out.ravel().round(2)}")

print(
    "최종 예측:",
    out.ravel().round(3),
    "→ 반올림:",
    (out.ravel() > 0.5).astype(int),
    "정답:",
    y.ravel().astype(int),
)

# ── 3. 은닉층이 한 일 ───────────────────────────
title("3. 은닉층이 만든 '새 특징'")
h = np.tanh(X @ W1 + b1)
for xi, hi in zip(X.astype(int), h.round(2)):
    print(xi, "→", hi)
print("→ 은닉층이 입력을 '직선으로 가를 수 있는 모양' 으로 바꿔 준 거예요. 이게 딥러닝의 핵심!")
