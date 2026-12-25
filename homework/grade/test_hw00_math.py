"""과제 0 채점기"""

import math

import pytest
from hw00_math import cosine_similarity, derivative, dot, matmul, mean_std, norm, softmax


def test_1_dot():
    assert dot([1, 2, 3], [4, 5, 6]) == 32
    with pytest.raises(ValueError):
        dot([1, 2], [1, 2, 3])


def test_2_norm():
    assert norm([3, 4]) == pytest.approx(5.0)
    assert norm([0, 0]) == 0


def test_3_cosine():
    assert cosine_similarity([1, 2], [2, 4]) == pytest.approx(1.0)
    assert cosine_similarity([1, 0], [0, 3]) == pytest.approx(0.0)
    assert cosine_similarity([1, 1], [-1, -1]) == pytest.approx(-1.0)


def test_4_matmul():
    assert matmul([[1, 2], [3, 4]], [[5], [6]]) == [[17], [39]]
    assert matmul([[1, 0], [0, 1]], [[7, 8], [9, 10]]) == [[7, 8], [9, 10]]
    assert matmul([[1, 2, 3]], [[1], [1], [1]]) == [[6]]
    with pytest.raises(ValueError):
        matmul([[1, 2]], [[1, 2]])


def test_5_derivative():
    assert derivative(lambda x: x**2, 3) == pytest.approx(6.0, abs=1e-4)
    assert derivative(math.sin, 0) == pytest.approx(1.0, abs=1e-4)


def test_6_mean_std():
    m, s = mean_std([2, 4, 4, 4, 5, 5, 7, 9])
    assert m == pytest.approx(5.0)
    assert s == pytest.approx(2.0)


def test_7_softmax():
    p = softmax([1, 2, 3])
    assert sum(p) == pytest.approx(1.0)
    assert p[0] < p[1] < p[2]
    assert p[2] == pytest.approx(0.6652, abs=1e-4)


def test_7_softmax_큰수도_안전():
    assert softmax([1000, 1001]) == pytest.approx([0.2689, 0.7311], abs=1e-4)
