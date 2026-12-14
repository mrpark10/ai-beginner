"""M2 — 벡터: '숫자 여러 개를 한 줄로' 묶은 것.

책·학생을 숫자 목록(벡터)으로 바꾸고, 길이 · 거리 · 내적 · 코사인 유사도로
'얼마나 비슷한가' 를 계산합니다. (14장 임베딩, 19장 RAG 검색의 바탕)
실행: uv run examples/part0_math/m2_vectors.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np

from common import title

# ── 1. 벡터 = 특징을 숫자로 줄 세운 것 ────────────
title("1. 벡터 만들기")
features = ["SF", "추리", "로맨스", "역사"]
# 각 학생이 장르를 얼마나 좋아하는지 (0~5)
minsu = np.array([5, 4, 0, 1])
jiwoo = np.array([4, 5, 1, 0])
hana = np.array([0, 1, 5, 4])
print("특징 순서:", features)
print("민수:", minsu, " 지우:", jiwoo, " 하나:", hana)

# ── 2. 덧셈 · 스칼라 곱 ─────────────────────────
title("2. 벡터 더하기 · 곱하기")
print("민수 + 지우     =", minsu + jiwoo, " ← 같은 자리끼리 더해요")
print("민수 × 2        =", minsu * 2, " ← 모든 칸에 곱해요")
print("(민수+지우) / 2 =", (minsu + jiwoo) / 2, " ← 둘의 '평균 취향'")

# ── 3. 길이(노름)와 거리 ─────────────────────────
title("3. 길이와 거리")
print(f"민수 벡터의 길이 ‖민수‖ = √(5²+4²+0²+1²) = {np.linalg.norm(minsu):.3f}")
d_mj = np.linalg.norm(minsu - jiwoo)
d_mh = np.linalg.norm(minsu - hana)
print(f"거리(민수, 지우) = {d_mj:.3f}")
print(f"거리(민수, 하나) = {d_mh:.3f}")
print("→ 거리가 가까울수록 취향이 비슷해요. (9장 KNN 이 이 거리를 써요)")

# ── 4. 내적: 같은 자리끼리 곱해서 더하기 ──────────
title("4. 내적 (dot product)")
manual = sum(a * b for a, b in zip(minsu, jiwoo))
print("민수·지우 = 5×4 + 4×5 + 0×1 + 1×0 =", manual, "| np.dot =", np.dot(minsu, jiwoo))
print("민수·하나 =", np.dot(minsu, hana))
print("→ 같은 칸이 '둘 다 클 때' 값이 커져요. 취향이 겹치면 큼!")

# ── 5. 코사인 유사도: 방향만 비교 ─────────────────
title("5. 코사인 유사도")


def cosine(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


print(f"cos(민수, 지우) = {cosine(minsu, jiwoo):.3f}")
print(f"cos(민수, 하나) = {cosine(minsu, hana):.3f}")
super_fan = minsu * 3  # 민수랑 취향은 같은데 모든 점수가 3배인 사람
print(
    f"\n민수×3 (열정만 큰 같은 취향): 거리 = {np.linalg.norm(minsu - super_fan):.2f}, "
    f"코사인 = {cosine(minsu, super_fan):.3f}"
)
print("→ 거리는 '멀다' 고 하지만 코사인은 1.0 (방향이 똑같음).")
print("  글의 길이가 달라도 '주제' 가 같으면 비슷하다고 보고 싶을 때 코사인을 써요. (14·19장)")

# ── 6. 추천: 가장 비슷한 사람 찾기 ─────────────────
title("6. 추천해 보기")
new_student = np.array([4, 3, 0, 2])
people = {"민수": minsu, "지우": jiwoo, "하나": hana}
ranked = sorted(people.items(), key=lambda kv: -cosine(new_student, kv[1]))
for name, vec in ranked:
    print(f"새 학생 ↔ {name}: {cosine(new_student, vec):.3f}")
print(f"→ '{ranked[0][0]}' 가 읽은 책을 추천하면 되겠네요. 99장 AI 사서의 추천이 이 원리예요.")

# ── 7. 여러 벡터 한꺼번에 (행렬로 미리보기) ─────────
title("7. 한 번에 계산 (M3 미리보기)")
M = np.array([minsu, jiwoo, hana])  # 3명 × 4특징
norms = np.linalg.norm(M, axis=1, keepdims=True)
unit = M / norms  # 길이 1 로 맞추기(정규화)
sim = unit @ unit.T  # 모든 쌍의 코사인 유사도를 한 번에
print("코사인 유사도 표 (민수·지우·하나):")
print(sim.round(3))
