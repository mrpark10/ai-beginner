"""===== 과제 11 — 신경망을 numpy 로 =====  (11장)

▶ 채점: uv run pytest homework -k hw11

1번 sigmoid(z), relu(z) — numpy 배열을 받아 같은 모양으로
    sigmoid(0) = 0.5,  relu([-1, 2]) = [0, 2]
2번 forward(x, W1, b1, W2, b2) — 2층 신경망 앞으로 계산
    h = relu(x @ W1 + b1),  출력 = sigmoid(h @ W2 + b2)
3번 mse(y, y_hat) — 평균 제곱 오차
4번 gradient_step(w, b, x, y, lr) — 직선 y_hat = w*x + b 를 경사 하강법으로 **한 걸음** 고친 (새 w, 새 b)
    손실은 MSE.  dL/dw = mean(2 * (y_hat - y) * x),  dL/db = mean(2 * (y_hat - y))
    새 w = w - lr * dL/dw  (b 도 같은 방식)
5번 fit_line(x, y, lr=0.05, steps=2000) — gradient_step 을 steps 번 반복해서 (w, b)
    y = 2x + 1 데이터로 하면 w ≈ 2, b ≈ 1 이 나와야 해요
"""

import numpy as np


def sigmoid(z: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO 1번")


def relu(z: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO 1번")


def forward(x, W1, b1, W2, b2) -> np.ndarray:
    raise NotImplementedError("TODO 2번")


def mse(y: np.ndarray, y_hat: np.ndarray) -> float:
    raise NotImplementedError("TODO 3번")


def gradient_step(
    w: float, b: float, x: np.ndarray, y: np.ndarray, lr: float
) -> tuple[float, float]:
    raise NotImplementedError("TODO 4번")


def fit_line(
    x: np.ndarray, y: np.ndarray, lr: float = 0.05, steps: int = 2000
) -> tuple[float, float]:
    raise NotImplementedError("TODO 5번")
