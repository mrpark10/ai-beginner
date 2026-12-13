"""3장 — AI 를 위한 파이썬 기초.

자바·자바스크립트를 아는 사람이 파이썬으로 넘어올 때 필요한 것만 모았어요.
실행: uv run examples/part1_python/ch03_python_basics.py
"""

from dataclasses import dataclass


def title(text: str) -> None:
    print(f"\n{'=' * 10} {text} {'=' * 10}")


# ── 1. 변수와 자료형 ─────────────────────────────
title("1. 변수와 자료형")
name = "별을 세는 고양이"  # str  (자바의 String)
pages = 312  # int
rating = 4.5  # float
is_new = False  # bool  (True / False 는 대문자!)
print(type(name), type(pages), type(rating), type(is_new))
print(f"{name} — {pages}쪽, 평점 {rating}")  # f-string = 자바스크립트의 `${}`

# ── 2. 리스트 · 딕셔너리 · 튜플 · 세트 ───────────
title("2. 컬렉션")
scores = [90, 75, 88]  # list  : 순서 O, 수정 O
scores.append(100)
print("list:", scores, "첫 번째:", scores[0], "마지막:", scores[-1], "앞 두 개:", scores[:2])

book = {"title": "화성 정원사", "pages": 428}  # dict : 키 → 값
book["rating"] = 4.7
print("dict:", book, "제목:", book["title"], "없는 키:", book.get("year", "모름"))

point = (3, 4)  # tuple : 수정 X (좌표·크기처럼 고정된 묶음)
x, y = point  # 풀기(unpacking)
print("tuple:", point, "x =", x, "y =", y)

genres = set(["SF", "추리", "SF"])  # set : 중복 X (SF 는 하나만 남아요)
print("set:", genres)

# ── 3. 조건문과 반복문 ───────────────────────────
title("3. 조건문 · 반복문")
for score in scores:  # 중괄호 대신 '들여쓰기' 로 블록을 나눠요
    if score >= 90:
        grade = "A"
    elif score >= 80:
        grade = "B"
    else:
        grade = "C"
    print(score, "→", grade)

for i, score in enumerate(scores):  # 번호가 필요하면 enumerate
    print(f"{i}번째 점수 {score}")

for key, value in book.items():  # 딕셔너리는 items()
    print(key, "=", value)

# ── 4. 컴프리헨션 (AI 코드에서 정말 자주 봐요) ──
title("4. 컴프리헨션")
squares = [n * n for n in range(5)]
evens = [n for n in range(10) if n % 2 == 0]
lengths = {word: len(word) for word in ["사과", "바나나", "키위"]}
print(squares, evens, lengths)

# ── 5. 함수 · 기본값 · 키워드 인자 · 타입 힌트 ───
title("5. 함수")


def average(numbers: list[float], round_to: int = 1) -> float:
    """숫자 목록의 평균. 타입 힌트는 '설명용' 이라 틀려도 실행은 돼요."""
    if not numbers:
        return 0.0
    return round(sum(numbers) / len(numbers), round_to)


print(average([90, 75, 88]))
print(average([90, 75, 88], round_to=3))  # 키워드 인자: 이름으로 넘기기


def describe(*args, **kwargs) -> None:
    """*args = 위치 인자 묶음(tuple), **kwargs = 이름 인자 묶음(dict)."""
    print("args:", args, "kwargs:", kwargs)


describe(1, 2, model="claude", max_tokens=100)

double = lambda n: n * 2  # 이름 없는 작은 함수
print(sorted(["SF", "과학", "추리"], key=len), double(21))

# ── 6. 클래스와 dataclass ───────────────────────
title("6. 클래스")


class Counter:
    def __init__(self, start: int = 0):  # 생성자 (자바의 constructor)
        self.value = start  # self = 자바의 this

    def up(self) -> None:
        self.value += 1

    def __repr__(self) -> str:  # print 했을 때 보이는 모양
        return f"Counter({self.value})"


c = Counter()
c.up()
c.up()
print(c)


@dataclass  # 데이터만 담는 클래스는 이걸로 한 줄 끝 (자바의 record 와 비슷)
class Book:
    title: str
    author: str
    pages: int = 0


b = Book("신경망 첫걸음", "김코딩", 330)
print(b, b == Book("신경망 첫걸음", "김코딩", 330))

# ── 7. 예외 처리 ────────────────────────────────
title("7. 예외 처리")
try:
    int("삼백")
except ValueError as e:
    print("숫자로 못 바꿔요:", e)
finally:
    print("finally 는 항상 실행")

# ── 8. 파일 읽기 (with) ─────────────────────────
title("8. 파일 읽기")
from pathlib import Path

csv_path = Path(__file__).resolve().parents[2] / "data" / "books.csv"
with open(csv_path, encoding="utf-8") as f:  # with: 끝나면 자동으로 닫아 줘요
    header = f.readline().strip()
    first = f.readline().strip()
print("헤더:", header)
print("첫 줄:", first[:40], "...")
