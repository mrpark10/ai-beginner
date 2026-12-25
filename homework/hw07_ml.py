"""===== 과제 7 — 머신러닝 =====  (7장 흐름, 8장 회귀, 9장 분류, 10장 모델 개선)

▶ 채점: uv run pytest homework -k hw07
▶ 데이터: scikit-learn 에 들어 있는 유방암 진단 데이터 (load_breast_cancer) — 인터넷 없이 돼요

1번 (7장) split_and_scale(X, y) — (X_train, X_test, y_train, y_test) 를 돌려줘요
    - test_size=0.2, random_state=42, stratify=y (양성/음성 비율을 양쪽에 똑같이)
    - StandardScaler 는 **훈련 데이터로만 fit** 하고, 시험 데이터는 transform 만! (데이터 누수 방지)
2번 (9장) train_classifier(X_train, y_train) — 분류 모델을 학습해서 돌려줘요
    시험 데이터 정확도 0.95 이상이면 통과 (LogisticRegression 이면 충분해요)
3번 (9장) precision_recall_f1(y_true, y_pred) — sklearn 없이 직접! (정밀도, 재현율, F1) 튜플
    양성은 1.  정밀도 = TP/(TP+FP), 재현율 = TP/(TP+FN), F1 = 2PR/(P+R).  분모가 0 이면 0.0
4번 (8장) rmse(y_true, y_pred) — 평균 제곱근 오차.  rmse([1, 2, 3], [1, 2, 5]) → 약 1.1547
5번 (10장) best_k(X, y, ks) — KNeighborsClassifier 의 k 후보 중 5겹 교차 검증(cross_val_score, cv=5)
    평균 정확도가 가장 높은 k. 같으면 작은 k
    ⚠️ 거리 기반이라 스케일이 중요해요 → make_pipeline(StandardScaler(), KNeighborsClassifier(k))
"""

import numpy as np


def split_and_scale(X: np.ndarray, y: np.ndarray):
    raise NotImplementedError("TODO 1번")


def train_classifier(X_train: np.ndarray, y_train: np.ndarray):
    raise NotImplementedError("TODO 2번")


def precision_recall_f1(y_true, y_pred) -> tuple[float, float, float]:
    raise NotImplementedError("TODO 3번")


def rmse(y_true, y_pred) -> float:
    raise NotImplementedError("TODO 4번")


def best_k(X: np.ndarray, y: np.ndarray, ks: list[int]) -> int:
    raise NotImplementedError("TODO 5번")
