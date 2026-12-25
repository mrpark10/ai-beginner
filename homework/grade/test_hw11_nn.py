"""과제 11 채점기"""

import numpy as np
import pytest
from hw11_nn import fit_line, forward, gradient_step, mse, relu, sigmoid


def test_1_activations():
    assert sigmoid(np.array(0.0)) == pytest.approx(0.5)
    assert np.allclose(sigmoid(np.array([-100.0, 100.0])), [0, 1])
    assert np.array_equal(relu(np.array([-1, 0, 2])), [0, 0, 2])


def test_2_forward():
    x = np.array([[1.0, 2.0]])
    W1 = np.array([[1.0, -1.0], [0.5, 1.0]])
    b1 = np.array([0.0, -2.0])
    W2 = np.array([[1.0], [1.0]])
    b2 = np.array([-2.0])
    # h = relu([2, -1+2-2=-1]) = [2, 0] → sigmoid(2 + 0 - 2) = 0.5
    assert forward(x, W1, b1, W2, b2) == pytest.approx(np.array([[0.5]]))


def test_3_mse():
    assert mse(np.array([1, 2, 3]), np.array([1, 2, 5])) == pytest.approx(4 / 3)


def test_4_gradient_step():
    x = np.array([1.0, 2.0])
    y = np.array([3.0, 5.0])
    # w=0,b=0 → y_hat=0, err=[-3,-5]  dw=mean(2*err*x)=(-6-20)/2=-13  db=mean(2*err)=-8
    w, b = gradient_step(0.0, 0.0, x, y, lr=0.1)
    assert (w, b) == (pytest.approx(1.3), pytest.approx(0.8))


def test_5_fit_line():
    x = np.linspace(-1, 1, 50)
    y = 2 * x + 1
    w, b = fit_line(x, y)
    assert w == pytest.approx(2, abs=0.01) and b == pytest.approx(1, abs=0.01)
