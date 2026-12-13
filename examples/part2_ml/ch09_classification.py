"""9장 — 분류: '종류' 를 예측하기 + 제대로 평가하기.

유방암 진단 데이터(양성/악성)로 모델 3개를 비교하고,
정확도만 보면 안 되는 이유(정밀도·재현율)를 확인합니다.
마지막엔 도서관 대출 데이터로 '연체 예측' 을 해 봐요.
실행: uv run examples/part2_ml/ch09_classification.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from common import DATA, title

# ── 1. 데이터 ───────────────────────────────────
title("1. 유방암 진단 데이터")
data = load_breast_cancer()
X, y = data.data, data.target  # target: 0=악성, 1=양성
print("모양:", X.shape, "양성 비율:", f"{y.mean():.0%}")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)

# ── 2. 모델 3개 비교 ────────────────────────────
title("2. 모델 비교")
models = {
    "로지스틱 회귀": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    "결정 트리": DecisionTreeClassifier(max_depth=4, random_state=42),
    "KNN (이웃 5)": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5)),
}
for name, m in models.items():
    m.fit(X_train, y_train)
    print(f"{name:<12} 시험 정확도 {m.score(X_test, y_test):.3f}")

# ── 3. 혼동 행렬 ────────────────────────────────
title("3. 혼동 행렬")
best = models["로지스틱 회귀"]
pred = best.predict(X_test)
cm = confusion_matrix(y_test, pred)
print("            예측:악성  예측:양성")
print(f"실제:악성   {cm[0, 0]:>8}  {cm[0, 1]:>8}   ← 오른쪽 칸 = 놓친 악성 (가장 위험!)")
print(f"실제:양성   {cm[1, 0]:>8}  {cm[1, 1]:>8}")

# ── 4. 정확도의 함정 ────────────────────────────
title("4. 정확도의 함정")
rng = np.random.default_rng(0)
y_rare = (rng.random(1000) < 0.05).astype(int)  # 100명 중 5명만 '환자(1)'
always_zero = np.zeros_like(y_rare)  # 무조건 '정상' 이라고 말하는 엉터리 모델
print(f"엉터리 모델 정확도 {accuracy_score(y_rare, always_zero):.1%}  ← 높아 보이지만")
print(f"엉터리 모델 재현율 {recall_score(y_rare, always_zero):.1%}  ← 환자를 한 명도 못 찾음!")

# ── 5. 정밀도 · 재현율 ──────────────────────────
title("5. 정밀도 · 재현율 (악성=0 을 '찾을 대상' 으로)")
print(
    f"정밀도 {precision_score(y_test, pred, pos_label=0):.3f}  = 악성이라고 한 것 중 진짜 악성 비율"
)
print(f"재현율 {recall_score(y_test, pred, pos_label=0):.3f}  = 진짜 악성 중 찾아낸 비율")
print(classification_report(y_test, pred, target_names=["악성", "양성"], digits=3))

# ── 6. 임계값 바꾸기 ────────────────────────────
title("6. 임계값(threshold)")
proba_malignant = best.predict_proba(X_test)[:, 0]  # 악성일 확률
for th in [0.5, 0.3, 0.1]:
    p = np.where(proba_malignant >= th, 0, 1)
    print(
        f"악성 확률 ≥ {th:.1f} 이면 악성 → 재현율 {recall_score(y_test, p, pos_label=0):.3f}, "
        f"정밀도 {precision_score(y_test, p, pos_label=0):.3f}"
    )
print("→ 임계값을 낮추면 놓치는 환자는 줄지만, 괜히 걱정시키는 경우가 늘어요.")

# ── 7. 우리 도서관: 연체 예측 ───────────────────
title("7. 도서관 연체 예측")
books = pd.read_csv(DATA / "books.csv")
loans = pd.read_csv(DATA / "loans.csv").merge(
    books[["id", "pages"]], left_on="book_id", right_on="id"
)
loans["month"] = pd.to_datetime(loans["date"]).dt.month
loans["exam"] = loans["month"].isin([6, 12]).astype(int)
features = ["pages", "grade", "exam"]
Xl, yl = loans[features], loans["late"]
Xl_train, Xl_test, yl_train, yl_test = train_test_split(
    Xl, yl, test_size=0.25, random_state=0, stratify=yl
)
clf = make_pipeline(StandardScaler(), LogisticRegression()).fit(Xl_train, yl_train)
print(
    f"시험 정확도 {clf.score(Xl_test, yl_test):.3f} (항상 '안 늦음' 이라고 하면 {1 - yl_test.mean():.3f})"
)
coefs = clf[-1].coef_[0]
for f, c in zip(features, coefs):
    print(f"  {f:<6} 가중치 {c:+.2f}")
print(
    "→ 세 특징 모두 + : 두꺼운 책·높은 학년·시험 기간일수록 연체 확률↑ (데이터에 숨긴 규칙을 찾았어요)"
)
sample = pd.DataFrame(
    [{"pages": 520, "grade": 3, "exam": 1}, {"pages": 190, "grade": 1, "exam": 0}]
)
print("520쪽·3학년·시험기간 연체 확률:", f"{clf.predict_proba(sample)[0, 1]:.1%}")
print("190쪽·1학년·평소   연체 확률:", f"{clf.predict_proba(sample)[1, 1]:.1%}")
