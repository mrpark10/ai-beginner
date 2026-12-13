"""19장 — RAG: 내 문서를 찾아서(Retrieval) 프롬프트에 붙여(Augmented) 답하게(Generation).

data/library_guide.md (도서관 이용 안내) 에 대한 질문에 '근거를 들어' 답하는 Q&A.
실행: uv run examples/part4_llm/ch19_rag.py
"""

import sys
from dataclasses import dataclass
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import DATA
from llm import MODEL, get_client, mode_label, text_of


@dataclass
class Chunk:
    id: int
    section: str
    text: str


# ── 1. 나누기 (chunking) ────────────────────────
def load_chunks(path: Path) -> list[Chunk]:
    """'## 제목' 단위로 자르고, 문장(줄) 2개씩 묶어 작은 조각으로 만들어요."""
    chunks: list[Chunk] = []
    section = ""
    lines: list[str] = []

    def flush():
        for i in range(0, len(lines), 2):
            chunks.append(Chunk(len(chunks) + 1, section, " ".join(lines[i : i + 2])))

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("## "):
            flush()
            section, lines = line[3:], []
        elif line.startswith("- "):
            lines.append(line[2:])
    flush()
    return chunks


# ── 2. 찾기 (retrieval) ─────────────────────────
class Retriever:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 3))
        self.matrix = self.vectorizer.fit_transform([f"{c.section} {c.text}" for c in chunks])

    def search(self, query: str, k: int = 3) -> list[tuple[Chunk, float]]:
        scores = cosine_similarity(self.vectorizer.transform([query]), self.matrix)[0]
        best = scores.argsort()[::-1][:k]
        return [(self.chunks[i], float(scores[i])) for i in best]


# ── 3. 프롬프트에 붙이기 (augmentation) ────────
def build_prompt(question: str, found: list[tuple[Chunk, float]]) -> str:
    docs = "\n".join(
        f'<document index="{n}" section="{c.section}">\n{c.text}\n</document>'
        for n, (c, _) in enumerate(found, 1)
    )
    return (
        f"<documents>\n{docs}\n</documents>\n\n"
        "위 문서만 근거로 질문에 답해. 답의 근거가 된 문서 번호를 [1] 처럼 붙여. "
        "문서에 없는 내용이면 '안내문에 없는 내용이에요. 사서 선생님께 문의해 주세요.' 라고 답해.\n\n"
        f"<question>{question}</question>"
    )


# ── 4. 답하기 (generation) ──────────────────────
def answer(client, retriever: Retriever, question: str, verbose: bool = True) -> str:
    found = retriever.search(question)
    if verbose:
        for c, score in found:
            print(f"  📄 {score:.2f} [{c.section}] {c.text[:50]}")
    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        system="너는 학교 도서관 안내 도우미야. 존댓말로 두세 문장 안에 답해.",
        messages=[{"role": "user", "content": build_prompt(question, found)}],
    )
    return text_of(response)


# ── 5. 검색 품질 재기 ───────────────────────────
EVAL = [  # (질문, 정답이 들어 있는 구역)
    ("책은 몇 권까지 빌릴 수 있나요?", "2. 대출 규칙"),
    ("반납이 늦으면 돈을 내야 하나요?", "3. 연체"),
    ("토요일에도 도서관 여나요?", "1. 운영 시간"),
    ("읽고 싶은 책이 없으면 어떻게 해요?", "5. 희망 도서 신청"),
    ("열람실에서 과자 먹어도 돼요?", "6. 열람실과 컴퓨터"),
    ("예약한 책은 언제까지 찾아가야 해요?", "4. 예약"),
    ("독서 인증서는 어떻게 받아요?", "7. 도서부와 행사"),
]


def retrieval_hit_rate(retriever: Retriever, k: int = 3) -> float:
    hits = sum(any(c.section == section for c, _ in retriever.search(q, k)) for q, section in EVAL)
    return hits / len(EVAL)


def main() -> None:
    chunks = load_chunks(DATA / "library_guide.md")
    print(f"조각 {len(chunks)}개로 나눴어요. 예: [{chunks[0].section}] {chunks[0].text}")
    retriever = Retriever(chunks)
    print(f"검색 적중률(top-3): {retrieval_hit_rate(retriever):.0%}")

    client = get_client()
    print(mode_label(client))
    for q in [
        "책 연장은 몇 번 할 수 있어요?",
        "시험 기간에는 몇 시까지 열어요?",
        "도서관에서 고양이 키워요?",
    ]:
        print(f"\n🙋 {q}")
        print("🤖", answer(client, retriever, q))


if __name__ == "__main__":
    main()
