"""과제 3 채점기"""

import dataclasses

from hw03_python import Book, count_words, passed_names, summarize, top_n


def test_1_count_words():
    assert count_words("AI is fun. AI is hard!") == {"ai": 2, "is": 2, "fun": 1, "hard": 1}
    assert count_words("") == {}


def test_2_top_n():
    assert top_n({"b": 2, "a": 2, "c": 5}, 2) == [("c", 5), ("a", 2)]
    assert top_n({"x": 1}, 3) == [("x", 1)]


def test_3_passed_names():
    students = [
        {"name": "민준", "score": 82},
        {"name": "서연", "score": 65},
        {"name": "지호", "score": 70},
    ]
    assert passed_names(students, 70) == ["민준", "지호"]


def test_4_book_dataclass():
    assert dataclasses.is_dataclass(Book), "@dataclass 를 붙였나요?"
    b = Book("화성 정원사", 428)
    assert b.rating == 0.0
    assert b.is_long() is True
    assert Book("짧은 책", 120, 4.0).is_long() is False
    assert Book("a", 1, 2.0) == Book("a", 1, 2.0)


def test_5_summarize():
    books = [
        Book("별을 세는 고양이", 312, 4.5),
        Book("화성 정원사", 428, 4.7),
        Book("코딩 첫걸음", 200, 3.8),
    ]
    assert summarize(books) == "책 3권, 평균 평점 4.33, 가장 긴 책: 화성 정원사(428쪽)"
    assert summarize([]) == "책이 없어요"
