"""===== 과제 12 — PyTorch =====  (12장 기초, 13장 CNN)

▶ 채점: uv run pytest homework -k hw12

1번 TinyNet — nn.Module. 입력 4개 → 은닉 16개(ReLU) → 출력 3개 (붓꽃 3종류 분류용)
    __init__ 에서 층을 만들고, forward 에서 연결해요. 출력에 softmax 는 붙이지 않아요 (CrossEntropyLoss 가 해 줘요)
2번 count_params(model) — 학습할 수 있는 숫자(파라미터)의 개수
    TinyNet 이면 (4×16 + 16) + (16×3 + 3) = 131
3번 train(model, X, y, epochs=200, lr=0.05) — 손실 기록(list[float], epoch 마다 하나)을 돌려줘요
    순서: optimizer.zero_grad() → 예측 → loss → loss.backward() → optimizer.step()
    (Adam, CrossEntropyLoss)
4번 accuracy(model, X, y) — 정확도 (0~1). 💡 torch.no_grad() 안에서, argmax(dim=1)
5번 conv_output_size(size, kernel, stride=1, padding=0) — CNN 층을 지난 뒤 가로(세로) 크기
    (size + 2×padding - kernel) // stride + 1.   28, 3 → 26,   28, 3, padding=1 → 28
"""

import torch
from torch import nn


class TinyNet(nn.Module):
    def __init__(self):
        super().__init__()
        # TODO 1번

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        raise NotImplementedError("TODO 1번")


def count_params(model: nn.Module) -> int:
    raise NotImplementedError("TODO 2번")


def train(
    model: nn.Module, X: torch.Tensor, y: torch.Tensor, epochs: int = 200, lr: float = 0.05
) -> list[float]:
    raise NotImplementedError("TODO 3번")


def accuracy(model: nn.Module, X: torch.Tensor, y: torch.Tensor) -> float:
    raise NotImplementedError("TODO 4번")


def conv_output_size(size: int, kernel: int, stride: int = 1, padding: int = 0) -> int:
    raise NotImplementedError("TODO 5번")
