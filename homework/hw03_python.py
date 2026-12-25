"""===== 과제 3 — AI 를 위한 파이썬 =====  (3장)

▶ 채점: uv run pytest homework -k hw03

1번 count_words(text) — 단어별 개수 딕셔너리. 소문자로 바꾸고, 공백으로 나누고, 앞뒤의 문장부호 .,!? 는 떼요
    count_words("AI is fun. AI is hard!") → {"ai": 2, "is": 2, "fun": 1, "hard": 1}
2번 top_n(counts, n) — 개수가 많은 순서로 (단어, 개수) n 개. 개수가 같으면 단어 가나다(알파벳)순
    top_n({"b": 2, "a": 2, "c": 5}, 2) → [("c", 5), ("a", 2)]
    💡 sorted(..., key=lambda kv: (-kv[1], kv[0]))
3번 passed_names(students, cutoff) — 리스트 컴프리헨션 한 줄로! 점수가 cutoff 이상인 학생 이름
    students = [{"name": "민준", "score": 82}, {"name": "서연", "score": 65}]
    passed_names(students, 70) → ["민준"]
4번 Book 데이터 클래스 — @dataclass 로 title(str), pages(int), rating(float, 기본값 0.0)
    + 메서드 is_long() — 400쪽 이상이면 True
5번 summarize(books) — Book 리스트를 받아 f-string 한 줄 요약
    "책 3권, 평균 평점 4.33, 가장 긴 책: 화성 정원사(428쪽)"   (평균은 소수 둘째 자리까지)
    빈 리스트면 "책이 없어요"
"""

from dataclasses import dataclass


def count_words(text: str) -> dict[str, int]:
    raise NotImplementedError("TODO 1번")


def top_n(counts: dict[str, int], n: int) -> list[tuple[str, int]]:
    raise NotImplementedError("TODO 2번")


def passed_names(students: list[dict], cutoff: int) -> list[str]:
    raise NotImplementedError("TODO 3번")


# TODO 4번 — @dataclass 를 붙이고 칸을 적으세요
class Book:
    pass


def summarize(books: list[Book]) -> str:
    raise NotImplementedError("TODO 5번")
