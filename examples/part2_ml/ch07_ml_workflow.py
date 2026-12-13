"""7장 — 머신러닝의 흐름: 데이터 → 나누기 → 학습 → 예측 → 평가.

붓꽃(iris) 데이터: 꽃잎·꽃받침 길이 4개로 품종 3개를 맞히기.
실행: uv run examples/part2_ml/ch07_ml_workflow.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

from common import title

# ── 1. 데이터: X(특징) 와 y(정답) ───────────────
title("1. 데이터")
iris = load_iris()
X, y = iris.data, iris.target
print("X 모양:", X.shape, "← 꽃 150송이 × 특징 4개")
print("특징 이름:", iris.feature_names)
print("정답 이름:", list(iris.target_names))
print("첫 송이:", X[0], "→ 정답", iris.target_names[y[0]])

# ── 2. 나누기: 공부용(train) / 시험용(test) ────
title("2. train / test 나누기")
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,  # stratify: 품종 비율을 똑같이
)
print("공부용:", X_train.shape, "시험용:", X_test.shape)

# ── 3. 학습 (fit) ───────────────────────────────
title("3. 학습")
model = DecisionTreeClassifier(max_depth=3, random_state=42)
model.fit(X_train, y_train)  # ← 이 한 줄이 '학습'
print("학습 끝! 모델:", model)

# ── 4. 예측 (predict) ───────────────────────────
title("4. 예측")
pred = model.predict(X_test[:5])
for p, t in zip(pred, y_test[:5]):
    mark = "✅" if p == t else "❌"
    print(f"{mark} 예측 {iris.target_names[p]:<10} 정답 {iris.target_names[t]}")
new_flower = [[5.0, 3.4, 1.5, 0.2]]
print("처음 보는 꽃:", iris.target_names[model.predict(new_flower)[0]])
print("확률:", model.predict_proba(new_flower).round(2))

# ── 5. 평가 (score) ─────────────────────────────
title("5. 평가")
print(f"공부용 정확도 {model.score(X_train, y_train):.3f}")
print(f"시험용 정확도 {model.score(X_test, y_test):.3f}  ← 진짜 실력은 이쪽!")

# ── 6. 과적합 눈으로 보기 ───────────────────────
title("6. 과적합 (overfitting)")
X2_train, X2_test, y2_train, y2_test = train_test_split(X, y, test_size=0.5, random_state=1)
print(f"{'깊이':>4} | {'공부용':>6} | {'시험용':>6}")
for depth in [1, 2, 3, 5, 10, None]:
    m = DecisionTreeClassifier(max_depth=depth, random_state=0).fit(X2_train, y2_train)
    print(
        f"{str(depth):>4} | {m.score(X2_train, y2_train):>6.3f} | {m.score(X2_test, y2_test):>6.3f}"
    )
print("→ 깊이가 깊어지면 공부용은 1.0(암기) 이 되지만 시험용은 더 좋아지지 않아요.")

# ── 7. 모델이 배운 규칙 보기 ────────────────────
title("7. 모델이 배운 규칙")
from sklearn.tree import export_text

print(export_text(model, feature_names=[n.replace(" (cm)", "") for n in iris.feature_names]))
