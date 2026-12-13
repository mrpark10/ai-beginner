"""data/loans.csv 를 만드는 스크립트 (5·9·99장에서 사용).

진짜 도서관 기록이 아니라 '규칙이 숨어 있는' 가짜 데이터예요.
  - 책이 두꺼울수록(pages) 늦게 반납할 확률이 올라가요.
  - 학년이 높을수록(바빠서) 조금 더 늦어요.
  - 시험 기간(6월·12월)에는 늦게 반납하는 학생이 많아요.
머신러닝 모델이 이 규칙을 '스스로' 찾아내는지 보는 게 목표예요.

실행: uv run scripts/make_loans.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(42)  # 시드를 고정하면 매번 같은 데이터가 나와요

books = pd.read_csv(ROOT / "data" / "books.csv")
n = 600

book_ids = rng.choice(books["id"], size=n, p=None)
grades = rng.integers(1, 4, size=n)  # 1~3학년
months = rng.integers(1, 13, size=n)
days = rng.integers(1, 29, size=n)

pages = books.set_index("id").loc[book_ids, "pages"].to_numpy()
exam = np.isin(months, [6, 12]).astype(int)

# 늦을 '점수' = 규칙 + 우연(노이즈)
score = (pages - 330) / 80 + (grades - 2) * 0.5 + exam * 1.2 + rng.normal(0, 0.8, size=n)
late = (score > 0.6).astype(int)
days_kept = np.clip(np.round(10 + score * 4 + rng.normal(0, 2, size=n)), 1, 40).astype(int)

loans = pd.DataFrame(
    {
        "loan_id": np.arange(1, n + 1),
        "student_id": rng.integers(1001, 1121, size=n),
        "grade": grades,
        "book_id": book_ids,
        "date": [f"2025-{m:02d}-{d:02d}" for m, d in zip(months, days)],
        "days_kept": days_kept,
        "late": late,
    }
)
# 실제 데이터처럼 '빈칸(결측치)' 을 조금 섞어요 — 5장에서 처리하는 연습
missing = rng.choice(n, size=12, replace=False)
loans["days_kept"] = loans["days_kept"].astype("Int64")
loans.loc[missing, "days_kept"] = pd.NA

loans.to_csv(ROOT / "data" / "loans.csv", index=False)
print(f"data/loans.csv 저장: {len(loans)}건, 연체 비율 {loans['late'].mean():.0%}")
