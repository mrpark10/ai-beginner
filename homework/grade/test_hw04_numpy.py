"""과제 4 채점기"""

import ast
import inspect
import time

import hw04_numpy
import numpy as np
from hw04_numpy import clip_outliers, one_hot, pairwise_distance, standardize, top_k_indices


def test_0_for문_금지():
    one_hot(np.array([0]), 1)  # 먼저 풀어야 검사해요
    tree = ast.parse(inspect.getsource(hw04_numpy))
    loops = [n for n in ast.walk(tree) if isinstance(n, (ast.For, ast.While, ast.comprehension))]
    assert not loops, "for / while / 컴프리헨션 없이 numpy 연산으로만 풀어요"


def test_1_standardize():
    x = np.array([[1.0, 10.0], [2.0, 20.0], [3.0, 30.0]])
    z = standardize(x)
    assert np.allclose(z.mean(axis=0), 0)
    assert np.allclose(z.std(axis=0), 1)
    assert z.shape == x.shape


def test_2_one_hot():
    out = one_hot(np.array([0, 2, 1]), 3)
    assert np.array_equal(out, [[1, 0, 0], [0, 0, 1], [0, 1, 0]])
    assert np.issubdtype(out.dtype, np.integer)


def test_3_clip_outliers():
    x = np.array([-5, 0, 5, 50])
    assert np.array_equal(clip_outliers(x, 0, 10), [0, 0, 5, 10])
    assert np.array_equal(x, [-5, 0, 5, 50]), "원본을 바꾸면 안 돼요"


def test_4_pairwise_distance():
    a = np.array([[0, 0], [3, 4]])
    b = np.array([[0, 0], [6, 8], [3, 0]])
    d = pairwise_distance(a, b)
    assert d.shape == (2, 3)
    assert np.allclose(d, [[0, 10, 3], [5, 5, 4]])


def test_4_빠르기():
    rng = np.random.default_rng(0)
    a, b = rng.random((300, 16)), rng.random((300, 16))
    start = time.perf_counter()
    d = pairwise_distance(a, b)
    assert time.perf_counter() - start < 0.5
    assert np.isclose(d[0, 0], np.linalg.norm(a[0] - b[0]))


def test_5_top_k():
    assert list(top_k_indices(np.array([0.1, 0.9, 0.5]), 2)) == [1, 2]
    assert list(top_k_indices(np.array([3, 1, 2]), 3)) == [0, 2, 1]
