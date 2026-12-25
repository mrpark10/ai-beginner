"""===== 과제 5 — Pandas =====  (5장)

▶ 채점: uv run pytest homework -k hw05
▶ 데이터: data/books.csv (책 30권), data/loans.csv (대출 600건) — 5장 예제와 같은 파일이에요

1번 load() — 두 CSV 를 읽어 (books, loans) 튜플로. loans 의 date 열은 날짜 타입(datetime)으로
    💡 pd.read_csv(..., parse_dates=["date"])
2번 late_rate_by_grade(loans) — 학년별 연체율(late 의 평균)을 Series 로, 학년 오름차순
3번 top_books(books, loans, n) — 많이 빌린 책 n 권의 DataFrame. 열은 ["title", "count"], count 큰 순
    💡 loans 의 book_id 개수 세기 → books 와 merge (books 의 id ↔ loans 의 book_id)
4번 monthly_loans(loans) — 월별 대출 수 Series. 인덱스는 "2025-01" 같은 글자, 오름차순
    💡 loans["date"].dt.strftime("%Y-%m")
5번 genre_summary(books) — 장르별 책 수(count)와 평균 평점(avg_rating, 소수 둘째 자리 반올림)
    DataFrame, 인덱스는 장르, avg_rating 큰 순
"""

from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    raise NotImplementedError("TODO 1번")


def late_rate_by_grade(loans: pd.DataFrame) -> pd.Series:
    raise NotImplementedError("TODO 2번")


def top_books(books: pd.DataFrame, loans: pd.DataFrame, n: int) -> pd.DataFrame:
    raise NotImplementedError("TODO 3번")


def monthly_loans(loans: pd.DataFrame) -> pd.Series:
    raise NotImplementedError("TODO 4번")


def genre_summary(books: pd.DataFrame) -> pd.DataFrame:
    raise NotImplementedError("TODO 5번")
