"""10장 — 모델 개선: 전처리 · 교차 검증 · 하이퍼파라미터 · 비지도 학습.

실행: uv run examples/part2_ml/ch10_improve.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.datasets import load_wine
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from common import DATA, title

X, y = load_wine(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)

# ── 1. 스케일링이 왜 필요한가 ───────────────────
title("1. 스케일링")
print("특징별 범위가 제각각:", X.min(axis=0)[:4].round(1), "~", X.max(axis=0)[:4].round(1))
raw = KNeighborsClassifier().fit(X_train, y_train).score(X_test, y_test)
scaled = Pipeline([("scale", StandardScaler()), ("knn", KNeighborsClassifier())])
scaled.fit(X_train, y_train)
print(f"KNN 스케일링 전 {raw:.3f} → 후 {scaled.score(X_test, y_test):.3f}")
print("→ 거리를 재는 모델은 '큰 숫자' 특징에 끌려가요. 평균 0·표준편차 1 로 맞추면 공평해져요.")

# ── 2. 교차 검증 ────────────────────────────────
title("2. 교차 검증 (5-fold)")
scores = cross_val_score(scaled, X_train, y_train, cv=5)
print("다섯 번의 점수:", scores.round(3), f"→ 평균 {scores.mean():.3f} ± {scores.std():.3f}")
print("→ 한 번만 나눠서 재면 '운' 이 섞여요. 여러 번 재서 평균을 봐요.")

# ── 3. 하이퍼파라미터 찾기 (GridSearch) ────────
title("3. GridSearchCV")
grid = GridSearchCV(
    Pipeline([("scale", StandardScaler()), ("knn", KNeighborsClassifier())]),
    param_grid={"knn__n_neighbors": [1, 3, 5, 9, 15], "knn__weights": ["uniform", "distance"]},
    cv=5,
)
grid.fit(X_train, y_train)
print("가장 좋은 조합:", grid.best_params_, f"교차검증 {grid.best_score_:.3f}")
print(f"시험 점수 {grid.score(X_test, y_test):.3f}  ← 시험 데이터는 '마지막에 한 번만'")

# ── 4. 랜덤 포레스트 + 특징 중요도 ──────────────
title("4. 랜덤 포레스트")
forest = RandomForestClassifier(n_estimators=200, random_state=42).fit(X_train, y_train)
print(f"시험 정확도 {forest.score(X_test, y_test):.3f}")
names = load_wine().feature_names
top = np.argsort(forest.feature_importances_)[::-1][:3]
for i in top:
    print(f"  중요한 특징: {names[i]:<30} {forest.feature_importances_[i]:.3f}")

# ── 5. 글자(범주형) 특징 다루기: 원-핫 인코딩 ──
title("5. 원-핫 인코딩")
books = pd.read_csv(DATA / "books.csv")
loans = pd.read_csv(DATA / "loans.csv").merge(
    books[["id", "genre", "pages"]], left_on="book_id", right_on="id"
)
loans["exam"] = pd.to_datetime(loans["date"]).dt.month.isin([6, 12]).astype(int)
print(pd.get_dummies(books["genre"]).head(3).astype(int).iloc[:, :5])
pre = ColumnTransformer(
    [
        ("num", StandardScaler(), ["pages", "grade", "exam"]),
        ("cat", OneHotEncoder(handle_unknown="ignore"), ["genre"]),
    ]
)
pipe = Pipeline(
    [
        ("pre", pre),
        ("forest", RandomForestClassifier(n_estimators=200, max_depth=5, random_state=0)),
    ]
)
cv = cross_val_score(pipe, loans[["pages", "grade", "exam", "genre"]], loans["late"], cv=5)
print(f"연체 예측(장르 포함) 교차검증 정확도 {cv.mean():.3f}")

# ── 6. 비지도 학습: K-평균 군집 ─────────────────
title("6. K-평균 (정답 없이 묶기)")
feat = books[["pages", "rating"]].to_numpy()
feat_scaled = StandardScaler().fit_transform(feat)
km = KMeans(n_clusters=3, n_init=10, random_state=0).fit(feat_scaled)
books["group"] = km.labels_
for g, part in books.groupby("group"):
    print(
        f"그룹 {g}: 평균 {part['pages'].mean():.0f}쪽, 평점 {part['rating'].mean():.2f} → "
        + ", ".join(part["title"].head(3))
    )
print("→ 정답(라벨) 없이도 '두껍고 평점 높은 책' 같은 묶음을 스스로 찾아요.")
