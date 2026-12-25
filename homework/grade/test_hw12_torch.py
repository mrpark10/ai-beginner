"""과제 12 채점기 — 붓꽃(iris) 데이터로 진짜 학습해 봐요"""

import pytest
import torch
from hw12_torch import TinyNet, accuracy, conv_output_size, count_params, train
from sklearn.datasets import load_iris
from sklearn.preprocessing import StandardScaler


@pytest.fixture(scope="module")
def iris():
    d = load_iris()
    X = torch.tensor(StandardScaler().fit_transform(d.data), dtype=torch.float32)
    y = torch.tensor(d.target)
    return X, y


def test_1_shape():
    out = TinyNet()(torch.zeros(5, 4))
    assert out.shape == (5, 3)


def test_2_count_params():
    assert count_params(TinyNet()) == 131


def test_3_4_train_and_accuracy(iris):
    torch.manual_seed(0)
    X, y = iris
    model = TinyNet()
    losses = train(model, X, y, epochs=200, lr=0.05)
    assert len(losses) == 200
    assert all(isinstance(v, float) for v in losses), "loss.item() 으로 숫자만 담아요"
    assert losses[-1] < losses[0] / 5, "손실이 충분히 줄지 않았어요"
    acc = accuracy(model, X, y)
    assert isinstance(acc, float) and acc >= 0.95


def test_5_conv_output_size():
    assert conv_output_size(28, 3) == 26
    assert conv_output_size(28, 3, padding=1) == 28
    assert conv_output_size(28, 2, stride=2) == 14
