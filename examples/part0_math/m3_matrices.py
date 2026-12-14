"""M3 — 행렬: 벡터 여러 개를 쌓은 표, 그리고 '변환 기계'.

행렬곱을 손으로 계산해 보고, shape 규칙 · 전치 · 회전을 확인한 뒤
신경망의 한 층이 '행렬곱 + 더하기' 라는 걸 직접 봅니다.
실행: uv run examples/part0_math/m3_matrices.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np

from common import title

# ── 1. 행렬 = 표 ────────────────────────────────
title("1. 행렬은 숫자 표")
# 3명 학생 × 2과목 (국어, 수학)
scores = np.array([[80, 90], [70, 60], [100, 85]])
print(scores)
print("shape =", scores.shape, "→ (행 3개, 열 2개) = 3×2 행렬")
print("2번째 학생:", scores[1], "| 수학 점수들:", scores[:, 1])

# ── 2. 행렬 × 벡터 = 가중합 여러 개 ────────────────
title("2. 행렬 × 벡터")
weights = np.array([0.4, 0.6])  # 국어 40%, 수학 60% 로 환산
manual = [row[0] * weights[0] + row[1] * weights[1] for row in scores]
print("손으로 계산:", [round(float(v), 1) for v in manual])
print("scores @ weights =", scores @ weights)
print("→ 행마다 '내적(M2)' 을 한 번씩. 행렬곱은 내적을 한꺼번에 하는 것!")

# ── 3. 행렬 × 행렬 ──────────────────────────────
title("3. 행렬 × 행렬")
# 환산 방식 2가지: (A) 수학 중시 0.4/0.6, (B) 국어 중시 0.7/0.3
W = np.array([[0.4, 0.7], [0.6, 0.3]])  # 2과목 × 2방식
result = scores @ W
print("scores (3×2) @ W (2×2) = (3×2)")
print(result)
print("result[0,1] = 첫 학생의 B 방식 점수 = 80×0.7 + 90×0.3 =", 80 * 0.7 + 90 * 0.3)

# ── 4. shape 규칙 ───────────────────────────────
title("4. shape 규칙: (a×b) @ (b×c) = (a×c)")
A = np.ones((3, 2))
B = np.ones((2, 4))
print(f"{A.shape} @ {B.shape} = {(A @ B).shape}")
try:
    A @ np.ones((3, 4))
except ValueError as e:
    print("(3,2) @ (3,4) → 에러!", str(e).split("\n")[0][:70])
print("→ 안쪽 숫자(b)가 같아야 해요. 딥러닝 에러의 절반은 이 shape 불일치예요.")

# ── 5. 전치(T) ──────────────────────────────────
title("5. 전치 — 행과 열 바꾸기")
print("scores.T (2×3) =")
print(scores.T)
print("scores.T @ scores (2×2) — 과목끼리의 내적 =")
print(scores.T @ scores)

# ── 6. 행렬 = 공간을 바꾸는 기계 ──────────────────
title("6. 행렬은 변환: 회전 · 늘이기")
point = np.array([1.0, 0.0])
theta = np.pi / 2  # 90도
rotate = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
stretch = np.array([[2.0, 0.0], [0.0, 0.5]])
print("점 (1, 0) 을 90도 회전 →", (rotate @ point).round(3))
print("점 (1, 1) 을 가로 2배, 세로 0.5배 →", stretch @ np.array([1.0, 1.0]))
print("→ 신경망의 각 층은 데이터를 '돌리고 늘리고 접어서' 나누기 쉬운 모양으로 바꿔요.")

# ── 7. 신경망 한 층 = 행렬곱 + 편향 + 활성화 ───────
title("7. 신경망 한 층")
rng = np.random.default_rng(0)
X = rng.normal(size=(5, 4))  # 5개 샘플 × 4특징  (배치)
W1 = rng.normal(size=(4, 3))  # 4특징 → 3뉴런
b1 = np.zeros(3)
H = np.maximum(0, X @ W1 + b1)  # ReLU
print(f"X {X.shape} @ W1 {W1.shape} + b1 {b1.shape} → H {H.shape}")
print("파라미터 수 = 4×3 + 3 =", W1.size + b1.size)
print("H (5×3) =")
print(H.round(2))
print("→ 0 이 보이는 칸은 ReLU 가 음수를 0 으로 '잘라낸' 자리예요.")
print("→ 11장 XOR · 12장 nn.Linear(4, 3) 이 정확히 이 계산이에요.")
