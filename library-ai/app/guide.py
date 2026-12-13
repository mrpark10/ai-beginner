"""도서관 이용 안내(data/library_guide.md) 검색 — RAG 의 'R' (19장)."""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .config import DATA


class Guide:
    def __init__(self, path=DATA / "library_guide.md"):
        self.chunks: list[dict] = []
        section = ""
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if line.startswith("## "):
                section = line[3:]
            elif line.startswith("- "):
                self.chunks.append({"section": section, "text": line[2:]})
        self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 3))
        self.matrix = self.vectorizer.fit_transform(
            [f"{c['section']} {c['text']}" for c in self.chunks]
        )

    def search(self, question: str, k: int = 4) -> list[dict]:
        scores = cosine_similarity(self.vectorizer.transform([question]), self.matrix)[0]
        return [self.chunks[i] for i in scores.argsort()[::-1][:k]]
