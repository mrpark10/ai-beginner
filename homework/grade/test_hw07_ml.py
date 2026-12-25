"""과제 7 채점기"""

import numpy as np
import pytest
from hw07_ml import best_k, precision_recall_f1, rmse, split_and_scale, train_classifier
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split


@pytest.fixture(scope="module")
def cancer():
    d = load_breast_cancer()
    return d.data, d.target


def test_1_split_and_scale(cancer):
    X, y = cancer
    X_train, X_test, y_train, y_test = split_and_scale(X, y)
    assert len(X_train) == 455 and len(X_test) == 114
    # 같은 random_state·stratify 로 나눈 결과와 같은 줄인지 (y 로 비교)
    _, _, y_tr_ref, y_te_ref = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    assert np.array_equal(y_train, y_tr_ref) and np.array_equal(y_test, y_te_ref)
    assert np.allclose(X_train.mean(axis=0), 0, atol=1e-6), "훈련 데이터는 평균 0 이 돼야 해요"
    assert not np.allclose(X_test.mean(axis=0), 0, atol=1e-6), (
        "시험 데이터 평균도 정확히 0 이면 시험 데이터로 fit 한 거예요 (데이터 누수!)"
    )


def test_2_train_classifier(cancer):
    X, y = cancer
    X_train, X_test, y_train, y_test = split_and_scale(X, y)
    model = train_classifier(X_train, y_train)
    assert model.score(X_test, y_test) >= 0.95


def test_3_precision_recall_f1():
    y_true = [1, 1, 1, 0, 0, 1]
    y_pred = [1, 0, 1, 1, 0, 1]  # TP=3, FP=1, FN=1
    p, r, f = precision_recall_f1(y_true, y_pred)
    assert (p, r) == (pytest.approx(0.75), pytest.approx(0.75))
    assert f == pytest.approx(0.75)
    assert precision_recall_f1([0, 0], [0, 0]) == (0.0, 0.0, 0.0)


def test_4_rmse():
    assert rmse([1, 2, 3], [1, 2, 5]) == pytest.approx(1.1547, abs=1e-4)
    assert rmse(np.array([2.0]), np.array([2.0])) == 0


def test_5_best_k(cancer):
    from sklearn.model_selection import cross_val_score
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    X, y = cancer
    ks = [1, 3, 5, 7, 9]
    scores = {
        k: cross_val_score(
            make_pipeline(StandardScaler(), KNeighborsClassifier(k)), X, y, cv=5
        ).mean()
        for k in ks
    }
    expected = max(ks, key=lambda k: (scores[k], -k))
    assert best_k(X, y, ks) == expected
