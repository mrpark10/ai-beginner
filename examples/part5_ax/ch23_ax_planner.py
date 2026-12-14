"""23장 — AX 계획: '어떤 일을 AI 에게 맡길까?' 를 숫자로 정하기.

도서부의 업무 10개를 (얼마나 자주 · 얼마나 오래 · AI 가 잘하나 · 틀리면 얼마나 위험한가)
로 점수 매겨서 → 자동화 / 증강 / 사람 으로 나누고 → 아끼는 시간과 API 비용을 계산합니다.
실행: uv run examples/part5_ax/ch23_ax_planner.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd

from common import DATA, title

WEEKS_PER_MONTH = 4.3
PRICES = {  # 100만 토큰당 달러 (입력, 출력) — 바뀔 수 있으니 공식 가격표를 확인하세요
    "claude-haiku-4-5": (1.00, 5.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}
SAVE_RATE = {"🤖 자동화": 0.8, "🤝 증강": 0.5, "🧑 사람 (AI 는 자료만)": 0.2, "🧑 사람": 0.0}
WON_PER_DOLLAR = 1400  # 가정: 1달러 = 1400원
WON_PER_HOUR = 10_000  # 가정: 우리 시간 1시간의 가치 = 1만 원


def decide(row) -> str:
    """판정표: 'AI 가 잘하나(ai_fit)' × '틀리면 위험한가(risk)'."""
    if row.ai_fit <= 1:
        return "🧑 사람"  # LLM 이 할 수 없는 일 (몸으로 하는 일 등)
    if row.risk >= 4:
        return "🧑 사람 (AI 는 자료만)"  # 책임이 큰 결정은 사람이
    if row.ai_fit >= 5 and row.risk <= 2:
        return "🤖 자동화"  # 사람은 가끔 표본 검사만
    if row.ai_fit >= 3:
        return "🤝 증강"  # AI 초안 → 사람 검토
    return "🧑 사람"


tasks = pd.read_csv(DATA / "ax_tasks.csv")

# ── 1. 지금 얼마나 시간을 쓰나 ───────────────────
title("1. 업무 목록과 한 달 시간")
tasks["hours_month"] = tasks.per_week * tasks.minutes_each * WEEKS_PER_MONTH / 60
print(
    tasks[["task", "per_week", "minutes_each", "hours_month"]]
    .round({"hours_month": 1})
    .to_string(index=False)
)
print(f"\n합계: 한 달에 {tasks.hours_month.sum():.1f}시간")

# ── 2. 판정: 자동화 / 증강 / 사람 ──────────────────
title("2. 판정표 (AI 적합도 × 위험도)")
tasks["decision"] = tasks.apply(decide, axis=1)
print(tasks[["task", "ai_fit", "risk", "decision"]].to_string(index=False))

# ── 3. 아끼는 시간 ──────────────────────────────
title("3. 아끼는 시간")
tasks["saved_hours"] = tasks.hours_month * tasks.decision.map(SAVE_RATE)
print(tasks[["task", "decision", "hours_month", "saved_hours"]].round(1).to_string(index=False))
print(
    f"\n한 달 절약: {tasks.saved_hours.sum():.1f}시간 / {tasks.hours_month.sum():.1f}시간 "
    f"({tasks.saved_hours.sum() / tasks.hours_month.sum():.0%})"
)

# ── 4. 드는 돈 (API 비용) ─────────────────────────
title("4. 한 달 API 비용 (모델별)")
runs = tasks.per_week * WEEKS_PER_MONTH
uses_ai = tasks.decision != "🧑 사람"
for model, (p_in, p_out) in PRICES.items():
    dollars = (runs * (tasks.input_tokens * p_in + tasks.output_tokens * p_out) / 1e6)[
        uses_ai
    ].sum()
    print(f"{model:<18} ${dollars:6.3f}  ≈ {dollars * WON_PER_DOLLAR:,.0f}원")
print(
    "→ 이 정도 업무량이면 모델 비용은 '커피 한 잔' 도 안 돼요. 진짜 비용은 '만들고 관리하는 사람 시간'!"
)

# ── 5. ROI: 들인 것 대비 얻는 것 ──────────────────
title("5. ROI (투자 대비 효과)")
build_hours = 20  # 가정: 처음 만드는 데 20시간
upkeep_hours = 2  # 가정: 매달 점검·수정 2시간
p_in, p_out = PRICES["claude-sonnet-5-5"]
api_won = (runs * (tasks.input_tokens * p_in + tasks.output_tokens * p_out) / 1e6)[
    uses_ai
].sum() * WON_PER_DOLLAR
gain = tasks.saved_hours.sum() * WON_PER_HOUR
cost = upkeep_hours * WON_PER_HOUR + api_won
monthly = gain - cost
print(f"매달 얻는 것: 절약 {tasks.saved_hours.sum():.1f}시간 × 1만 원 = {gain:,.0f}원")
print(
    f"매달 드는 것: 점검 {upkeep_hours}시간 {upkeep_hours * WON_PER_HOUR:,}원 + API {api_won:,.0f}원"
)
print(f"매달 남는 것: {monthly:,.0f}원")
print(
    f"처음 만드는 비용 {build_hours}시간({build_hours * WON_PER_HOUR:,}원)을 "
    f"{build_hours * WON_PER_HOUR / monthly:.1f}달이면 회수"
)

# ── 6. 무엇부터? 파일럿 고르기 ─────────────────────
title("6. 첫 파일럿 고르기 (절약 시간 ÷ 위험)")
tasks["priority"] = tasks.saved_hours / tasks.risk
top = tasks[uses_ai].sort_values("priority", ascending=False).head(3)
for i, row in enumerate(top.itertuples(), 1):
    print(f"{i}위 {row.task:<14} 절약 {row.saved_hours:4.1f}시간/월 · 위험 {row.risk} · {row.note}")
print("→ '자주 하고 · 틀려도 괜찮고 · 결과를 잴 수 있는' 일부터 작게 시작해요.")
print(
    "  1위는 이미 19장(RAG)·99장(AI 사서)에서 만들었죠? 24장에서는 2위 '건의함 분류' 를 만들어요."
)
