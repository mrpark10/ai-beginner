"""도서 카탈로그(data/books.csv) 검색과 '비슷한 책' 추천 — 머신러닝 부분 (14장 TF-IDF)."""

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .config import DATA


class Catalog:
    def __init__(self, csv_path=DATA / "books.csv"):
        self.books = pd.read_csv(csv_path)
        text = (
            self.books["title"]
            + " "
            + self.books["author"]
            + " "
            + self.books["genre"]
            + " "
            + self.books["description"]
        )
        self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 3))
        self.matrix = self.vectorizer.fit_transform(text)

    def _row(self, i: int, score: float | None = None) -> dict:
        b = self.books.iloc[i]
        item = {
            "id": int(b["id"]),
            "title": b["title"],
            "author": b["author"],
            "genre": b["genre"],
            "rating": float(b["rating"]),
            "description": b["description"],
        }
        if score is not None:
            item["score"] = round(score, 3)
        return item

    def search(self, query: str, k: int = 5) -> list[dict]:
        scores = cosine_similarity(self.vectorizer.transform([query]), self.matrix)[0]
        order = scores.argsort()[::-1][:k]
        return [self._row(i, float(scores[i])) for i in order if scores[i] > 0.05]

    def find_by_title(self, title: str) -> int | None:
        hit = self.books.index[self.books["title"] == title.strip()]
        return int(hit[0]) if len(hit) else None

    def similar(self, title: str, k: int = 3) -> list[dict]:
        """제목이 카탈로그에 있으면 그 책과, 없으면 제목 글자와 비슷한 책을 추천."""
        idx = self.find_by_title(title)
        query_vec = self.matrix[idx] if idx is not None else self.vectorizer.transform([title])
        scores = cosine_similarity(query_vec, self.matrix)[0]
        order = [i for i in scores.argsort()[::-1] if i != idx][:k]
        return [self._row(i, float(scores[i])) for i in order]
