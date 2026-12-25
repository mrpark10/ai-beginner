"""과제 5 채점기 — 기대값은 data/*.csv 를 직접 세어서 만들어요"""

import pandas as pd
import pytest
from hw05_pandas import genre_summary, late_rate_by_grade, load, monthly_loans, top_books


@pytest.fixture(scope="module")
def data():
    return load()


def test_1_load(data):
    books, loans = data
    assert len(books) == 30 and len(loans) == 600
    assert pd.api.types.is_datetime64_any_dtype(loans["date"]), "date 열이 날짜 타입이 아니에요"


def test_2_late_rate(data):
    _, loans = data
    s = late_rate_by_grade(loans)
    assert list(s.index) == sorted(loans["grade"].unique())
    for g in s.index:
        sub = loans[loans["grade"] == g]
        assert s[g] == pytest.approx(sub["late"].sum() / len(sub))


def test_3_top_books(data):
    books, loans = data
    top = top_books(books, loans, 3)
    assert list(top.columns) == ["title", "count"]
    assert len(top) == 3
    counts = loans["book_id"].value_counts()
    assert list(top["count"]) == sorted(top["count"], reverse=True)
    assert top["count"].iloc[0] == counts.max()
    first_title = books.loc[books["id"] == counts.idxmax(), "title"].iloc[0]
    assert first_title in set(top["title"][top["count"] == counts.max()])


def test_4_monthly(data):
    _, loans = data
    s = monthly_loans(loans)
    assert all(isinstance(i, str) and len(i) == 7 for i in s.index), "인덱스는 '2025-01' 같은 글자"
    assert list(s.index) == sorted(s.index)
    assert s.sum() == 600


def test_5_genre_summary(data):
    books, _ = data
    g = genre_summary(books)
    assert set(g.columns) >= {"count", "avg_rating"}
    assert g["count"].sum() == 30
    assert list(g["avg_rating"]) == sorted(g["avg_rating"], reverse=True)
    sf = books[books["genre"] == "SF"]
    assert g.loc["SF", "count"] == len(sf)
    assert g.loc["SF", "avg_rating"] == pytest.approx(
        sf["rating"].mean(), abs=0.006
    )  # 반올림 차이 허용
