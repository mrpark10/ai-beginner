"""6장 — 시각화: 그래프로 데이터 보기 (matplotlib).

그래프는 화면에 띄우지 않고 outputs/ 폴더에 PNG 로 저장해요.
실행: uv run examples/part1_python/ch06_visualization.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import DATA, OUTPUTS, setup_korean_font, title

setup_korean_font()
books = pd.read_csv(DATA / "books.csv")
loans = pd.read_csv(DATA / "loans.csv").merge(books, left_on="book_id", right_on="id")


def save(fig, name: str) -> None:
    path = OUTPUTS / name
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    print("저장:", path.relative_to(OUTPUTS.parent))


# ── 1. 선 그래프: 변화 ──────────────────────────
title("1. 선 그래프")
x = np.linspace(-3, 3, 100)
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(x, x**2, label="y = x² (손실 함수 모양)")
ax.plot(x, 1 / (1 + np.exp(-x)), label="시그모이드 (11장)")
ax.set_title("선 그래프")
ax.set_xlabel("x")
ax.legend()
ax.grid(alpha=0.3)
save(fig, "ch06_line.png")

# ── 2. 막대 그래프: 비교 ────────────────────────
title("2. 막대 그래프")
counts = books["genre"].value_counts()
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar(counts.index, counts.values, color="#4C72B0")
ax.set_title("장르별 책 수")
ax.set_ylabel("권")
save(fig, "ch06_bar.png")

# ── 3. 히스토그램: 분포 ─────────────────────────
title("3. 히스토그램")
fig, ax = plt.subplots(figsize=(6, 4))
ax.hist(loans["days_kept"].dropna(), bins=20, color="#55A868", edgecolor="white")
ax.set_title("대출 기간 분포")
ax.set_xlabel("빌린 날 수")
save(fig, "ch06_hist.png")

# ── 4. 산점도: 관계 ─────────────────────────────
title("4. 산점도")
fig, ax = plt.subplots(figsize=(6, 4))
colors = loans["late"].map({0: "#4C72B0", 1: "#C44E52"})
ax.scatter(loans["pages"], loans["days_kept"], c=colors, alpha=0.5, s=15)
ax.set_title("쪽수와 대출 기간 (빨강 = 연체)")
ax.set_xlabel("쪽수")
ax.set_ylabel("빌린 날 수")
save(fig, "ch06_scatter.png")

# ── 5. 여러 그래프 한 번에 (subplots) ──────────
title("5. subplots")
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
late_by_grade = loans.groupby("grade")["late"].mean()
axes[0].bar(late_by_grade.index.astype(str) + "학년", late_by_grade.values, color="#8172B2")
axes[0].set_title("학년별 연체율")
late_by_month = (
    loans.assign(month=pd.to_datetime(loans["date"]).dt.month).groupby("month")["late"].mean()
)
axes[1].plot(late_by_month.index, late_by_month.values, marker="o", color="#C44E52")
axes[1].set_title("월별 연체율")
axes[1].set_xticks(range(1, 13))
save(fig, "ch06_dashboard.png")
print("\noutputs/ 폴더의 PNG 파일을 열어 보세요.")
