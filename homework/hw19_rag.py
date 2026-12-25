"""===== 과제 19 — RAG (검색해서 답하기) =====  (14장 임베딩, 19장 RAG)

▶ 채점: uv run pytest homework -k hw19   (API 키 필요 없어요)

1번 chunk_text(text, size, overlap) — 글을 size 글자씩 자르되, 앞 조각과 overlap 글자씩 겹치게
    chunk_text("abcdefghij", 4, 1) → ["abcd", "defg", "ghij"]
    마지막 조각은 짧아도 괜찮아요. 단, 앞 조각에 이미 다 들어간 꼬리는 버려요
    overlap 이 size 이상이면 ValueError (영원히 안 끝나요!)
2번 cosine_top_k(query, matrix, k) — query 벡터와 matrix 의 각 행 코사인 유사도가 큰 순서로 (인덱스, 점수) k 개
    💡 행렬을 각 행의 길이로 나눠 두면 내적 한 번(@)으로 끝나요
3번 build_prompt(question, docs) — Claude 에게 보낼 글. 문서마다 <document index="1">내용</document> 로 감싸고,
    맨 끝에 질문을 둬요. 문서가 없으면 "모르면 모른다고 답하세요" 라는 문장이 꼭 들어가야 해요
    (문서가 있을 때도 넣으면 더 좋아요)
4번 hit_rate(results, answers) — 검색 평가. results[i] (찾은 문서 id 리스트) 안에 answers[i] (정답 id) 가 있는 비율
    hit_rate([[1, 2], [3, 4]], [2, 9]) → 0.5
"""

import numpy as np


def chunk_text(text: str, size: int, overlap: int) -> list[str]:
    raise NotImplementedError("TODO 1번")


def cosine_top_k(query: np.ndarray, matrix: np.ndarray, k: int) -> list[tuple[int, float]]:
    raise NotImplementedError("TODO 2번")


def build_prompt(question: str, docs: list[str]) -> str:
    raise NotImplementedError("TODO 3번")


def hit_rate(results: list[list[int]], answers: list[int]) -> float:
    raise NotImplementedError("TODO 4번")
