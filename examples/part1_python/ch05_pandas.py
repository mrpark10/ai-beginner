"""5장 — Pandas: 표(엑셀) 데이터 다루기.

data/books.csv (책 30권) 와 data/loans.csv (대출 기록 600건) 를 씁니다.
실행: uv run examples/part1_python/ch05_pandas.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # examples/common.py 를 쓰기 위해
import pandas as pd

from common import DATA, title

# ── 1. 읽고 훑어보기 ────────────────────────────
title("1. 읽고 훑어보기")
books = pd.read_csv(DATA / "books.csv")
print(books.head(3))  # 앞 3줄
print("모양(행, 열):", books.shape)
print(books.dtypes.to_string())
print(books[["pages", "rating"]].describe().round(1))  # 숫자 열 요약 통계

# ── 2. 열 고르기 · 행 고르기 ────────────────────
title("2. 고르기")
print(books["title"].head(3).tolist())  # 열 하나 = Series
print(books[["title", "rating"]].head(3))  # 열 여러 개 = DataFrame
print(books.loc[0, "title"], "/", books.iloc[1]["title"])  # loc=이름, iloc=번호

# ── 3. 조건으로 거르기 ──────────────────────────
title("3. 거르기")
good_sf = books[(books["genre"] == "SF") & (books["rating"] >= 4.5)]  # and 대신 &, 괄호 필수!
print(good_sf[["title", "rating"]])
print(books[books["title"].str.contains("마법")][["title"]])

# ── 4. 정렬 · 새 열 만들기 ──────────────────────
title("4. 정렬 · 새 열")
books["is_long"] = books["pages"] >= 400
books["age"] = 2025 - books["year"]
print(books.sort_values("rating", ascending=False)[["title", "rating", "is_long"]].head(5))

# ── 5. 그룹으로 묶어 요약 (groupby) ─────────────
title("5. groupby")
by_genre = books.groupby("genre").agg(권수=("id", "count"), 평균평점=("rating", "mean"))
print(by_genre.sort_values("평균평점", ascending=False).round(2))

# ── 6. 결측치(빈칸) 처리 ────────────────────────
title("6. 결측치")
loans = pd.read_csv(DATA / "loans.csv")
print("빈칸 개수:\n", loans.isna().sum().to_string())
median = loans["days_kept"].median()
loans["days_kept"] = loans["days_kept"].fillna(median)  # 중앙값으로 채우기
print(f"중앙값 {median} 로 채운 뒤 빈칸:", int(loans["days_kept"].isna().sum()))

# ── 7. 두 표 합치기 (merge = SQL 의 JOIN) ───────
title("7. merge")
merged = loans.merge(books[["id", "title", "genre", "pages"]], left_on="book_id", right_on="id")
top = merged.groupby("title").size().sort_values(ascending=False).head(5)
print("가장 많이 빌린 책 TOP 5:\n", top.to_string())
print(
    "\n장르별 연체율:\n", merged.groupby("genre")["late"].mean().sort_values().round(2).to_string()
)

# ── 8. 날짜 다루기 ──────────────────────────────
title("8. 날짜")
merged["date"] = pd.to_datetime(merged["date"])
merged["month"] = merged["date"].dt.month
print("월별 연체율:\n", merged.groupby("month")["late"].mean().round(2).to_string())
print("→ 6월·12월(시험 기간)이 높죠? 이런 '패턴' 을 모델이 배우게 돼요 (9장)")
