"""18~20장이 같이 쓰는 '도서관 도구' 들.

Claude 는 이 함수를 직접 실행하지 못해요.
Claude 가 "search_books 를 이 값으로 불러 줘" 라고 '요청' 하면, 우리 코드가 실행해서 결과를 돌려줘요.
"""

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import DATA

BOOKS = pd.read_csv(DATA / "books.csv")
RESERVATIONS: list[dict] = []  # 예약 기록 (메모리)

# ── Claude 에게 보여 줄 '도구 설명서' (JSON Schema) ──
TOOLS = [
    {
        "name": "search_books",
        "description": "도서관 책을 검색한다. 제목·저자·장르·소개글에 검색어가 들어간 책 목록을 돌려준다. "
        "사용자가 특정 주제나 장르, 작가의 책을 찾을 때 사용한다.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "검색어. 예: '우주', 'SF', '김코딩'"},
            },
            "required": ["query"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_book",
        "description": "책 id 로 책 한 권의 자세한 정보(쪽수, 평점, 출간 연도, 소개)를 가져온다.",
        "input_schema": {
            "type": "object",
            "properties": {"book_id": {"type": "integer", "description": "책 id (1부터 시작)"}},
            "required": ["book_id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "genre_stats",
        "description": "장르별 책 수와 평균 평점 통계를 돌려준다. 어떤 장르가 많은지, 평점이 높은지 물을 때 사용한다.",
        "input_schema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
]

# 20장 에이전트에서만 쓰는 '되돌리기 어려운' 도구
RESERVE_TOOL = {
    "name": "reserve_book",
    "description": "학생 이름으로 책을 예약한다. 실제로 예약 기록이 생기므로 사용자가 예약을 원할 때만 사용한다.",
    "input_schema": {
        "type": "object",
        "properties": {
            "book_id": {"type": "integer", "description": "예약할 책 id"},
            "student": {"type": "string", "description": "예약하는 학생 이름"},
        },
        "required": ["book_id", "student"],
        "additionalProperties": False,
    },
}


def search_books(query: str) -> list[dict]:
    words = [w for w in query.split() if w]
    text = (
        BOOKS["title"] + " " + BOOKS["author"] + " " + BOOKS["genre"] + " " + BOOKS["description"]
    )
    mask = pd.Series(False, index=BOOKS.index)
    for w in words:
        mask |= text.str.contains(w, regex=False)
    found = BOOKS[mask]
    return found[["id", "title", "author", "genre"]].head(5).to_dict(orient="records")


def get_book(book_id: int) -> dict:
    row = BOOKS[BOOKS["id"] == book_id]
    if row.empty:
        raise ValueError(f"id {book_id} 인 책이 없어요")
    return row.iloc[0].to_dict()


def genre_stats() -> list[dict]:
    g = BOOKS.groupby("genre").agg(count=("id", "count"), avg_rating=("rating", "mean")).round(2)
    return g.reset_index().to_dict(orient="records")


def reserve_book(book_id: int, student: str) -> dict:
    book = get_book(book_id)
    RESERVATIONS.append({"book_id": book_id, "student": student})
    return {"ok": True, "message": f"{student} 님 이름으로 '{book['title']}' 예약 완료"}


FUNCTIONS = {
    "search_books": search_books,
    "get_book": get_book,
    "genre_stats": genre_stats,
    "reserve_book": reserve_book,
}


def run_tool(name: str, args: dict) -> tuple[str, bool]:
    """도구를 실행하고 (결과 문자열, 에러 여부) 를 돌려준다."""
    try:
        result = FUNCTIONS[name](**args)
        return json.dumps(result, ensure_ascii=False, default=str), False
    except Exception as e:  # 도구가 실패해도 프로그램을 멈추지 말고 Claude 에게 알려 줘요
        return f"오류: {e}", True
