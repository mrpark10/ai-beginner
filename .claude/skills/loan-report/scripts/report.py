"""loans.csv 요약표를 마크다운으로 출력 (loan-report 스킬이 부르는 스크립트)."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
loans = pd.read_csv(ROOT / "data" / "loans.csv", parse_dates=["date"])

print("## 📊 대출 현황")
print(f"- 전체 대출: **{len(loans)}건**, 연체: **{loans.late.sum()}건** ({loans.late.mean():.1%})")
print(f"- 반납일 기록 없음: {loans.days_kept.isna().sum()}건")
print("\n| 학년 | 대출 | 연체율 |\n|---|---|---|")
for grade, g in loans.groupby("grade"):
    print(f"| {grade}학년 | {len(g)} | {g.late.mean():.1%} |")
by_month = loans.groupby(loans.date.dt.month).late.mean()
print("\n| 연체율 높은 달 | 연체율 |\n|---|---|")
for month, rate in by_month.sort_values(ascending=False).head(3).items():
    print(f"| {month}월 | {rate:.1%} |")
