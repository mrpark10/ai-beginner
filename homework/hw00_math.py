"""===== 과제 0 — AI 를 위한 수학 =====  (M1 ~ M6)

▶ 채점: uv run pytest homework -k hw00
▶ 직접 실행: uv run homework/hw00_math.py

numpy 없이 **파이썬 리스트와 for 문만** 써서 풀어요. 공식을 손으로 짜 보면 numpy 가 해 주는 일이 보여요.

1번 (M2 벡터) dot(a, b) — 내적.  dot([1, 2, 3], [4, 5, 6]) → 32
    길이가 다르면 ValueError
2번 (M2) norm(a) — 벡터 길이.  norm([3, 4]) → 5.0
3번 (M2) cosine_similarity(a, b) — dot / (norm × norm).  같은 방향 1.0, 직각 0.0, 반대 -1.0
    (19장 RAG 에서 '비슷한 문서 찾기' 에 그대로 써요)
4번 (M3 행렬) matmul(A, B) — 행렬 곱.  A 의 열 개수와 B 의 행 개수가 다르면 ValueError
    matmul([[1, 2], [3, 4]], [[5], [6]]) → [[17], [39]]
5번 (M4 미분) derivative(f, x, h=1e-5) — 수치 미분 (f(x+h) - f(x-h)) / 2h
    derivative(lambda x: x ** 2, 3) → 약 6.0
6번 (M6 통계) mean_std(xs) — (평균, 표준편차) 튜플. 표준편차는 n 으로 나누는 '모표준편차'
    mean_std([2, 4, 4, 4, 5, 5, 7, 9]) → (5.0, 2.0)
7번 (M5 확률·15장) softmax(zs) — 점수를 확률로. 합이 1, 큰 점수일수록 큰 확률
    💡 그냥 exp 하면 softmax([1000, 1001]) 에서 OverflowError! 가장 큰 값을 먼저 빼고 exp 해요 (결과는 똑같아요)
"""

import math


def dot(a: list[float], b: list[float]) -> float:
    raise NotImplementedError("TODO 1번")


def norm(a: list[float]) -> float:
    raise NotImplementedError("TODO 2번")


def cosine_similarity(a: list[float], b: list[float]) -> float:
    raise NotImplementedError("TODO 3번")


def matmul(A: list[list[float]], B: list[list[float]]) -> list[list[float]]:
    raise NotImplementedError("TODO 4번")


def derivative(f, x: float, h: float = 1e-5) -> float:
    raise NotImplementedError("TODO 5번")


def mean_std(xs: list[float]) -> tuple[float, float]:
    raise NotImplementedError("TODO 6번")


def softmax(zs: list[float]) -> list[float]:
    raise NotImplementedError("TODO 7번")


if __name__ == "__main__":
    print(dot([1, 2, 3], [4, 5, 6]), norm([3, 4]), softmax([1, 2, 3]))
