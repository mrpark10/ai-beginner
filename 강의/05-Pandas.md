# 05. Pandas — 표 데이터 다루기 📊

## 🎯 이 장을 마치면
- **DataFrame**(표) 과 **Series**(열 하나) 를 구분해요
- CSV 를 읽고 `head · shape · dtypes · describe` 로 **먼저 훑어봐요**
- 열·행 고르기(`[]`, `loc`, `iloc`), **조건 거르기**, 정렬, 새 열 만들기를 해요
- **groupby** 로 그룹별 요약을 해요
- **결측치**(빈칸)를 찾고 채워요
- **merge** 로 두 표를 합쳐요 (SQL 의 JOIN)

💻 예제: `examples/part1_python/ch05_pandas.py`
📁 데이터: `data/books.csv` (책 30권), `data/loans.csv` (대출 기록 600건)

> 💡 `loans.csv` 는 `scripts/make_loans.py` 가 만든 **가짜 데이터** 예요. 안에 "두꺼운 책 · 높은 학년 · 시험 기간(6·12월) 일수록 늦게 반납" 이라는 **규칙을 숨겨** 놨어요. 이 장에서 눈으로 찾고, 9장에서 모델이 스스로 찾게 할 거예요.

---

## 1. DataFrame = 파이썬 속 엑셀

```python
import pandas as pd

books = pd.read_csv("data/books.csv")
```

```
    id  title          author  genre  year  pages  rating  description
0    1  별을 세는 고양이   한여름   소설   2019    312     4.5  시골 마을 ...
1    2  화성 정원사       이도윤   SF     2022    428     4.7  화성 기지 ...
↑                     ↑
인덱스(행 이름)         열(column)
```

| 엑셀 | pandas |
|---|---|
| 시트 | **DataFrame** |
| 열 하나 | **Series** |
| 행 번호 | **index** |
| 필터 | 불리언 마스크 |
| 피벗 테이블 | **groupby** / `pivot_table` |
| VLOOKUP | **merge** |

---

## 2. ⭐ 처음 받은 데이터는 무조건 훑어보기

```python
books.head(3)  # 앞 3줄
books.shape  # (30, 8)  행 30, 열 8
books.dtypes  # 열마다 타입 (object = 글자)
books.describe()  # 숫자 열의 개수·평균·표준편차·최소·최대·사분위
books.info()  # 열별 빈칸 아닌 개수 + 타입
books["genre"].value_counts()  # 값별 개수
```

> 🔍 **데이터 과학의 80% 는 데이터 들여다보기·정리하기** 예요. 모델은 그 다음.

---

## 3. 고르기

```python
books["title"]  # 열 하나 → Series
books[["title", "rating"]]  # 열 여러 개 → DataFrame (대괄호 두 번!)
books.loc[0, "title"]  # loc: '이름' 으로 (행 이름 0, 열 이름 title)
books.iloc[1]  # iloc: '번호' 로 (두 번째 행)
books.loc[books["rating"] >= 4.5, ["title", "rating"]]  # 조건 + 열 동시에
```

### 조건 거르기

```python
good_sf = books[(books["genre"] == "SF") & (books["rating"] >= 4.5)]
#                                       ↑ and 대신 &, 각 조건은 괄호로!
books[books["title"].str.contains("마법")]  # 글자 포함
books[books["genre"].isin(["SF", "판타지"])]  # 여러 값 중 하나
```

---

## 4. 정렬 · 새 열

```python
books["is_long"] = books["pages"] >= 400  # 조건 → True/False 열
books["age"] = 2025 - books["year"]  # 계산 열 (벡터화)
books.sort_values("rating", ascending=False).head(5)
books.sort_values(["genre", "rating"], ascending=[True, False])  # 장르 순 → 평점 높은 순
```

---

## 5. ⭐ groupby — 나눠서 → 계산하고 → 합치기

```
          split                apply               combine
books ─▶ [SF 4권] ──────────▶ 평균 4.58 ─┐
         [과학 4권] ─────────▶ 평균 4.35 ─┼─▶ 장르별 평균 평점 표
         [추리 3권] ─────────▶ 평균 4.43 ─┘
```

```python
books.groupby("genre")["rating"].mean()  # 장르별 평균 평점
books.groupby("genre").agg(권수=("id", "count"), 평균평점=("rating", "mean"))
books.groupby(["genre", "is_long"]).size()  # 두 기준
```

---

## 6. 결측치(빈칸)

```python
loans = pd.read_csv("data/loans.csv")
loans.isna().sum()  # 열별 빈칸 수 → days_kept 12개
```

| 방법 | 코드 | 언제 |
|---|---|---|
| 지우기 | `loans.dropna()` | 빈칸이 아주 적을 때 |
| 평균으로 | `fillna(loans["days_kept"].mean())` | 값이 고르게 퍼져 있을 때 |
| **중앙값** 으로 | `fillna(loans["days_kept"].median())` | 튀는 값이 있을 때 (더 안전) |
| 특정 값으로 | `fillna(0)` / `fillna("모름")` | 빈칸의 의미가 분명할 때 |

> ⚠️ 빈칸을 그냥 두면 대부분의 모델(scikit-learn)은 **에러** 를 내요. 모델에 넣기 전에 꼭 처리!

---

## 7. merge — 두 표 합치기

```
loans (대출 기록)                    books (책 정보)
loan_id  book_id  late              id   title      genre
   1        3      1      ──join──▶   3   잃어버린…  판타지
```

```python
merged = loans.merge(
    books[["id", "title", "genre", "pages"]], left_on="book_id", right_on="id"
)  # 이름이 다르면 left_on / right_on
merged.groupby("title").size().sort_values(ascending=False).head(5)  # 인기 책 TOP 5
merged.groupby("genre")["late"].mean().sort_values()  # 장르별 연체율
```

| `how=` | 뜻 (SQL) |
|---|---|
| `"inner"` (기본) | 양쪽 다 있는 것만 (INNER JOIN) |
| `"left"` | 왼쪽은 전부 (LEFT JOIN) |

---

## 8. 날짜

```python
merged["date"] = pd.to_datetime(merged["date"])
merged["month"] = merged["date"].dt.month
merged.groupby("month")["late"].mean()
```

```
6     0.62   ← 시험 기간!
12    0.57   ← 시험 기간!
10    0.23
```

> 🔎 숨겨 둔 규칙이 보이죠? 이렇게 **데이터를 보고 가설을 세우는 것** 을 **탐색적 데이터 분석(EDA)** 이라고 해요. 9장에서 모델에게 `exam`(시험 기간 여부) 특징을 만들어 주면 정확도가 올라가요 — 이게 **특징 공학** 이에요.

---

## 9. 저장 · NumPy 로 바꾸기

```python
merged.to_csv("outputs/merged.csv", index=False)
X = books[["pages", "rating"]].to_numpy()  # scikit-learn 에 넣을 2차원 배열
```

---

## 😱 자주 하는 실수

| 실수 | 증상 | 해결 |
|---|---|---|
| `books["title", "rating"]` | KeyError | 열 여러 개는 **`[["a", "b"]]`** |
| 조건에 `and` | ValueError: truth value ambiguous | **`&`, `|` + 괄호** |
| `books[books.genre == "SF"]["x"] = 1` | SettingWithCopyWarning, 안 바뀜 | `books.loc[books.genre == "SF", "x"] = 1` |
| `sort_values` 했는데 그대로 | 결과를 안 받음 (새 표를 돌려줌) | `books = books.sort_values(...)` |
| 한글 CSV 가 깨짐 | 엑셀에서 저장한 cp949 파일 | `pd.read_csv(path, encoding="cp949")` |
| merge 후 행이 늘어남 | 키가 중복돼서 곱해짐 | 키가 고유한지 `df["id"].is_unique` |

---

## ✏️ 연습문제

> 📝 **직접 풀고 자동 채점까지:** 빈 과제 파일 [`homework/hw05_pandas.py`](../homework/hw05_pandas.py) → `uv run pytest homework -k hw05` ([과제 하는 법](../과제하는법.md))

**1.** 2020년 이후에 나온 책 중 평점이 4.5 이상인 책의 제목과 연도를, 연도 순으로.

<details>
<summary>정답 보기</summary>

```python
books[(books["year"] >= 2020) & (books["rating"] >= 4.5)].sort_values("year")[["title", "year"]]
```
</details>

**2.** 작가별 책 수와 평균 쪽수를 구하고, 책이 가장 많은 작가는?

<details>
<summary>정답 보기</summary>

```python
by_author = books.groupby("author").agg(권수=("id", "count"), 평균쪽수=("pages", "mean"))
by_author.sort_values("권수", ascending=False).head(1)
```
(여러 작가가 공동 1위일 수 있어요 — `head(3)` 으로 확인)
</details>

**3.** 학년별 평균 대출 기간(`days_kept`)과 연체율을 구하세요. 결측치는 중앙값으로 채운 뒤에.

<details>
<summary>정답 보기</summary>

```python
loans["days_kept"] = loans["days_kept"].fillna(loans["days_kept"].median())
loans.groupby("grade").agg(평균기간=("days_kept", "mean"), 연체율=("late", "mean")).round(2)
```
학년이 높을수록 연체율이 올라가요 (숨긴 규칙 ②).
</details>

**4.** 400쪽 이상 책과 미만 책의 연체율을 비교하세요.

<details>
<summary>정답 보기</summary>

```python
merged["is_long"] = merged["pages"] >= 400
merged.groupby("is_long")["late"].mean()
```
두꺼운 책의 연체율이 훨씬 높아요 (숨긴 규칙 ①).
</details>

**5.** 학생별 대출 횟수 TOP 3 와, 그 학생들의 연체율은?

<details>
<summary>정답 보기</summary>

```python
per_student = loans.groupby("student_id").agg(횟수=("loan_id", "count"), 연체율=("late", "mean"))
per_student.sort_values("횟수", ascending=False).head(3)
```
</details>

---

## ✅ 정리
- **DataFrame** = 표, **Series** = 열 하나. `pd.read_csv`
- 받자마자 **head · shape · dtypes · describe · isna().sum()**
- `[["a","b"]]` 열 고르기, `loc`(이름) / `iloc`(번호), 조건은 **`&` `|` + 괄호**
- **groupby + agg** = 나누고 계산하고 합치기
- 결측치: `dropna` / `fillna(중앙값)` — 모델 전에 꼭
- **merge** = JOIN. 데이터를 보고 가설 세우기 = **EDA**

---

👈 이전: [04. NumPy](04-NumPy.md) · 👉 다음: [06. 시각화](06-시각화.md)
