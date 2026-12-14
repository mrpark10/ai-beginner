"""24장 — 업무 자동화 파이프라인: 도서관 건의함 쪽지를 AI 로 분류하기.

  쪽지 → ① 분류(Claude 구조화 출력) → ② 평가(정답과 비교) → ③ 라우팅(급한 건 · 애매한 건)
       → ④ 사람 검토 큐 → ⑤ 효과 측정 → ⑥ 대량 처리(Batch API) 준비

API 키가 없으면 ① 을 '키워드 규칙 분류기' 가 대신해요. (연습 모드)
실행: uv run examples/part5_ax/ch24_ax_pipeline.py
"""

import sys
from collections import Counter
from pathlib import Path
from typing import Literal

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "part4_llm"))
import anthropic
import pandas as pd
from pydantic import BaseModel, Field

from common import DATA, title
from llm import MODEL, FakeClaude, get_client, mode_label

Category = Literal["시설", "도서요청", "운영", "칭찬", "기타"]


class Triage(BaseModel):
    """AI 가 쪽지 하나를 읽고 채워야 하는 '양식'."""

    category: Category
    urgent: bool = Field(description="누가 다칠 수 있는 안전 문제면 true")
    summary: str = Field(description="담당자가 읽을 한 줄 요약")
    confident: bool = Field(description="분류가 확실하면 true, 애매하면 false")


SYSTEM = """너는 별빛고등학교 도서관 건의함 담당 도우미야.
학생 쪽지를 읽고 아래 기준으로 분류해.
- 시설: 냉난방·전기·가구·조명·인터넷 등 고장이나 불편 (비꼬는 칭찬도 내용이 고장이면 시설)
- 도서요청: 책을 사 달라는 요청
- 운영: 여는 시간·대출 규칙·자리 등 운영 방식
- 칭찬: 고마움·좋았던 점
- 기타: 도서관과 관계없거나 위에 없는 것
urgent 는 '누가 다칠 수 있는' 경우에만 true 야. 애매하면 confident 를 false 로 해."""


# ── ① 분류 ──────────────────────────────────────
def classify_with_claude(client, text: str) -> Triage:
    response = client.messages.parse(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM,
        messages=[{"role": "user", "content": f"<쪽지>{text}</쪽지>"}],
        output_format=Triage,  # 이 양식 그대로 받기 (17장)
    )
    return response.parsed_output


# 쪽지를 '보기 전에' 상식으로 정한 단어들. (데이터를 보면서 맞추면 시험지를 보고 공부한 셈 — 7장 과적합)
KEYWORDS: dict[str, list[str]] = {
    "시설": ["고장", "에어컨", "의자", "조명", "와이파이", "콘센트", "책상"],
    "도서요청": ["사 주", "들여", "구입", "신간"],
    "운영": ["시간", "열어", "기간", "권수", "규칙"],
    "칭찬": ["감사", "고마", "최고", "좋아"],
}
DANGER = ["위험", "다칠", "불이", "냄새", "넘어질"]


def classify_with_rules(text: str) -> Triage:
    """연습 모드용 '키워드 규칙' 분류기 — AI 를 쓰기 전에 만들어 보는 기준선(baseline)."""
    hits = {cat: sum(word in text for word in words) for cat, words in KEYWORDS.items()}
    best = max(hits, key=hits.get)
    matched = [cat for cat, n in hits.items() if n > 0]
    category = best if hits[best] > 0 else "기타"
    return Triage(
        category=category,
        urgent=any(word in text for word in DANGER),
        summary=text[:30],
        confident=len(matched) == 1,  # 딱 한 종류만 걸렸을 때만 '확실'
    )


def classify(client, text: str) -> Triage:
    if isinstance(client, FakeClaude):
        return classify_with_rules(text)
    return classify_with_claude(client, text)


# ── ③ 라우팅 ────────────────────────────────────
def route(t: Triage) -> str:
    if t.urgent:
        return "🚨 즉시: 행정실 + 사서 선생님"
    if not t.confident:
        return "👀 사람 검토 큐"
    return {
        "시설": "🔧 행정실 주간 목록",
        "도서요청": "📚 다음 달 구입 후보",
        "운영": "🗂️ 도서부 회의 안건",
        "칭찬": "💌 게시판 공유",
        "기타": "📥 담임 전달",
    }[t.category]


def build_batch_requests(texts: dict[int, str]) -> list[dict]:
    """⑥ Batch API 용 요청 목록 (한꺼번에 맡기면 50% 싸요. 결과는 보통 수 분 ~ 24시간 안에)."""
    schema = anthropic.transform_schema(Triage)  # parse() 가 내부에서 하는 변환과 같아요
    return [
        {
            "custom_id": f"suggestion-{sid}",
            "params": {
                "model": MODEL,
                "max_tokens": 16000,
                "system": SYSTEM,
                "messages": [{"role": "user", "content": f"<쪽지>{text}</쪽지>"}],
                "output_config": {"format": {"type": "json_schema", "schema": schema}},
            },
        }
        for sid, text in texts.items()
    ]


def main() -> None:
    client = get_client()
    print("모드:", mode_label(client))
    if isinstance(client, FakeClaude):
        print(
            "→ 연습 모드에서는 ① 분류를 '키워드 규칙' 이 대신해요. 키를 넣으면 Claude 가 분류해요."
        )
    df = pd.read_csv(DATA / "suggestions.csv")

    title("① 분류")
    results = [classify(client, text) for text in df.text]
    df["pred"] = [r.category for r in results]
    df["pred_urgent"] = [r.urgent for r in results]
    df["confident"] = [r.confident for r in results]
    for row in df.head(6).itertuples():
        print(f"#{row.id:<2} {row.text[:28]:<30} → {row.pred}{' 🚨' if row.pred_urgent else ''}")

    title("② 평가 — 정답 30개와 비교")
    acc = (df.pred == df.category).mean()
    urgent_true = df[df.urgent == 1]
    caught = urgent_true.pred_urgent.sum()
    false_alarm = ((df.urgent == 0) & df.pred_urgent).sum()
    print(f"분류 정확도: {acc:.0%} ({(df.pred == df.category).sum()}/{len(df)})")
    print(f"급한 건 잡아냄(재현율): {caught}/{len(urgent_true)}   헛경보: {false_alarm}건")
    print("\n틀린 것들:")
    for row in df[df.pred != df.category].itertuples():
        print(f"  #{row.id:<2} 정답 {row.category:<4} 예측 {row.pred:<4} | {row.text[:36]}")
    print("→ 급한 건을 놓치는 게 제일 위험해요(9장 재현율). 정확도보다 '재현율' 을 먼저 봐요.")

    title("③ 라우팅")
    df["route"] = [route(r) for r in results]
    for dest, n in Counter(df.route).most_common():
        print(f"{dest:<22} {n}건")

    title("④ 사람 검토 큐")
    queue = df[df.route == "👀 사람 검토 큐"]
    for row in queue.itertuples():
        print(f"  #{row.id:<2} (1차 추측: {row.pred}) {row.text[:40]}")
    reviewed_ok = (queue.pred == queue.category).mean() if len(queue) else 1.0
    auto = df[(df.route != "👀 사람 검토 큐")]
    print(f"\n사람이 본 쪽지 {len(queue)}개 중 1차 추측이 맞은 비율 {reviewed_ok:.0%}")
    print(f"사람 없이 처리된 {len(auto)}개의 정확도 {(auto.pred == auto.category).mean():.0%}")
    print("→ '애매하면 사람에게' 규칙 덕분에 자동 처리분의 정확도가 올라가요.")

    title("⑤ 효과 측정")
    before = len(df) * 3  # 사람이 쪽지 하나에 3분
    after = len(queue) * 3 + len(df) * 0.2  # 검토 큐만 3분 + 전체 훑어보기 0.2분
    print(f"전: {before}분 → 후: {after:.0f}분  (절약 {1 - after / before:.0%})")

    title("⑥ 대량 처리 준비 — Batch API")
    requests = build_batch_requests(dict(zip(df.id, df.text)))
    first = requests[0]
    print(f"요청 {len(requests)}개 준비. 첫 번째 custom_id = {first['custom_id']}")
    print("params 키:", list(first["params"].keys()))
    print("보내려면: client.messages.batches.create(requests=requests)  ← 이 예제는 보내지 않아요")


if __name__ == "__main__":
    main()
