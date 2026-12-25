"""===== 과제 4 — NumPy =====  (4장)

▶ 채점: uv run pytest homework -k hw04

⚠️ for 문 금지! 배열 연산·브로드캐스팅·불리언 인덱싱으로만 풀어요 (채점기가 큰 배열로 시간을 재요).

1번 standardize(x) — 열(column)마다 (값 - 평균) / 표준편차.  결과의 열 평균은 0, 표준편차는 1
    💡 x.mean(axis=0), x.std(axis=0)
2번 one_hot(labels, num_classes) — [0, 2, 1] → [[1,0,0],[0,0,1],[0,1,0]]  (정수 배열)
    💡 np.eye(num_classes)[labels]
3번 clip_outliers(x, low, high) — low 보다 작으면 low, high 보다 크면 high 로 (원본은 그대로)
4번 pairwise_distance(a, b) — a 의 각 행과 b 의 각 행 사이 유클리드 거리 행렬 (모양: len(a) × len(b))
    💡 a[:, None, :] - b[None, :, :]  → (n, m, d) 로 브로드캐스팅
5번 top_k_indices(scores, k) — 점수가 큰 순서대로 인덱스 k 개
    top_k_indices(np.array([0.1, 0.9, 0.5]), 2) → array([1, 2])
"""

import numpy as np


def standardize(x: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO 1번")


def one_hot(labels: np.ndarray, num_classes: int) -> np.ndarray:
    raise NotImplementedError("TODO 2번")


def clip_outliers(x: np.ndarray, low: float, high: float) -> np.ndarray:
    raise NotImplementedError("TODO 3번")


def pairwise_distance(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO 4번")


def top_k_indices(scores: np.ndarray, k: int) -> np.ndarray:
    raise NotImplementedError("TODO 5번")
