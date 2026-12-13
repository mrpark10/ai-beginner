"""14장 — 텍스트와 임베딩: 글자를 숫자로, 의미를 벡터로.

1) 토큰화  2) 단어 가방(BoW)  3) TF-IDF 로 '비슷한 책' 검색
4) 밀집 벡터(임베딩)  5) 다음 글자 예측 미니 언어 모델 (15장 LLM 의 아주 작은 버전)
실행: uv run examples/part3_dl/ch14_text_embedding.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import torch
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from torch import nn

from common import DATA, title

books = pd.read_csv(DATA / "books.csv")
docs = (books["title"] + " " + books["genre"] + " " + books["description"]).tolist()

# ── 1. 토큰화 ───────────────────────────────────
title("1. 토큰화")
sentence = "로봇이 꿈을 꾸기 시작했다"
print("띄어쓰기 단위:", sentence.split())
print("글자 단위   :", list(sentence.replace(" ", "")))
print("2글자 조각  :", [sentence[i : i + 2] for i in range(len(sentence) - 1)][:8], "...")
print("→ 한국어는 '로봇이/로봇을/로봇은' 처럼 붙는 말이 많아서 글자 조각(n-gram)이 잘 통해요.")

# ── 2. 단어 가방 (Bag of Words) ─────────────────
title("2. 단어 가방")
mini = ["고양이가 별을 본다", "소년이 별을 센다", "로봇이 꿈을 꾼다"]
bow = CountVectorizer().fit(mini)
print("단어장:", bow.get_feature_names_out().tolist())
print(bow.transform(mini).toarray())
print("→ 문장 = '어떤 단어가 몇 번 나왔나' 를 센 숫자 벡터. 순서 정보는 사라져요.")

# ── 3. TF-IDF + 코사인 유사도로 책 검색 ─────────
title("3. TF-IDF 검색")
tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 3))  # 2~3글자 조각
doc_vectors = tfidf.fit_transform(docs)
print("책 벡터 모양:", doc_vectors.shape, "← 책 30권 × 글자조각 수")


def search(query: str, k: int = 3):
    q = tfidf.transform([query])
    scores = cosine_similarity(q, doc_vectors)[0]
    for i in scores.argsort()[::-1][:k]:
        print(f"  {scores[i]:.3f}  {books.loc[i, 'title']} ({books.loc[i, 'genre']})")


for q in ["우주 여행", "범인을 찾는 이야기", "딥러닝 공부"]:
    print(f"🔎 '{q}'")
    search(q)

# ── 4. 밀집 벡터(임베딩) ────────────────────────
title("4. 임베딩 (차원 줄이기)")
svd = TruncatedSVD(n_components=8, random_state=0)
dense = svd.fit_transform(doc_vectors)  # 수천 칸짜리 → 8칸짜리 '의미 요약' 벡터
print("8차원 벡터 예:", dense[1].round(2), f"({books.loc[1, 'title']})")
sims = cosine_similarity(dense)
target = books.index[books["title"] == "기계는 꿈을 꾸는가"][0]
order = sims[target].argsort()[::-1][1:4]
print(f"'{books.loc[target, 'title']}' 와 비슷한 책:", [books.loc[i, "title"] for i in order])
print("→ 진짜 서비스는 신경망으로 학습한 임베딩 모델(수백~수천 차원)을 써요. 원리는 같아요.")

# ── 5. 다음 글자 예측: 미니 언어 모델 ──────────
title("5. 미니 언어 모델 (다음 글자 맞히기)")
torch.manual_seed(0)
text = " ".join(books["description"].tolist())
chars = sorted(set(text))
stoi = {c: i for i, c in enumerate(chars)}  # 글자 → 번호 (토큰 ID)
itos = {i: c for c, i in stoi.items()}
ids = torch.tensor([stoi[c] for c in text])
context = 4  # 앞 4글자를 보고 다음 1글자를 맞혀요
X = torch.stack([ids[i : i + context] for i in range(len(ids) - context)])
Y = ids[context:]
print(f"글자 종류 {len(chars)}개, 학습 예제 {len(X)}개")
print("예제:", repr("".join(itos[int(i)] for i in X[100])), "→", repr(itos[int(Y[100])]))


class TinyLM(nn.Module):
    def __init__(self, vocab: int, dim: int = 32):
        super().__init__()
        self.embed = nn.Embedding(vocab, dim)  # 토큰 번호 → 벡터 (이게 '임베딩 층')
        self.net = nn.Sequential(
            nn.Flatten(), nn.Linear(context * dim, 128), nn.ReLU(), nn.Linear(128, vocab)
        )

    def forward(self, x):
        return self.net(self.embed(x))  # 다음 글자 '점수(logits)' 를 vocab 개


lm = TinyLM(len(chars))
opt = torch.optim.Adam(lm.parameters(), lr=3e-3)
for step in range(1501):
    batch = torch.randint(0, len(X), (128,))
    loss = nn.functional.cross_entropy(lm(X[batch]), Y[batch])
    opt.zero_grad()
    loss.backward()
    opt.step()
    if step % 500 == 0:
        print(f"step {step:4d} loss {loss.item():.3f}")


def generate(start: str, n: int = 40, temperature: float = 0.8) -> str:
    out = list(start)
    lm.eval()
    with torch.no_grad():
        for _ in range(n):
            x = torch.tensor([[stoi.get(c, 0) for c in out[-context:]]])
            logits = lm(x)[0] / temperature  # 온도: 낮을수록 '무난한' 글자만
            next_id = torch.multinomial(torch.softmax(logits, dim=0), 1).item()
            out.append(itos[next_id])
    return "".join(out)


for temp in [0.3, 1.0]:
    print(f"온도 {temp}: {generate('로봇과 ', temperature=temp)}")
print("→ loss 가 0 에 가까운 건 글이 너무 적어서 '통째로 외운' 것(과적합)이에요.")
print(
    "→ 그래서 문장 조각을 이어 붙인 흉내만 내죠. LLM 은 이걸 수조 개 토큰으로 아주 크게 만든 것이에요 (15장)."
)
