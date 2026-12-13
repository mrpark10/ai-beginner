"""13장 — 이미지 분류: 손글씨 숫자(0~9) 를 CNN 으로 맞히기.

scikit-learn 에 들어 있는 8×8 손글씨 1,797장을 씁니다 (인터넷 다운로드 없음).
실행: uv run examples/part3_dl/ch13_cnn_digits.py   (Mac 기준 수십 초)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib.pyplot as plt
import numpy as np
import torch
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from common import OUTPUTS, setup_korean_font, title

setup_korean_font()
torch.manual_seed(0)
device = "mps" if torch.backends.mps.is_available() else "cpu"

# ── 1. 데이터 준비 ──────────────────────────────
title("1. 데이터")
digits = load_digits()
images = digits.images / 16.0  # 픽셀 0~16 → 0~1 로 정규화
labels = digits.target
print("이미지:", images.shape, "← 1797장 × 8 × 8 픽셀")
print("첫 이미지(숫자", labels[0], "):")
for row in digits.images[0].astype(int):
    print("".join("█" if v > 8 else "▒" if v > 3 else " " for v in row))

X_train, X_test, y_train, y_test = train_test_split(
    images, labels, test_size=0.2, random_state=42, stratify=labels
)


def to_tensors(x, y):
    # CNN 입력 모양: (개수, 채널, 높이, 너비). 흑백이라 채널 = 1
    return torch.tensor(x, dtype=torch.float32).unsqueeze(1), torch.tensor(y)


train_ds = TensorDataset(*to_tensors(X_train, y_train))
test_ds = TensorDataset(*to_tensors(X_test, y_test))
train_dl = DataLoader(train_ds, batch_size=64, shuffle=True)  # 64장씩 섞어서
test_dl = DataLoader(test_ds, batch_size=256)


# ── 2. 모델 ─────────────────────────────────────
title("2. CNN 모델")


class DigitCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 16, kernel_size=3, padding=1),  # 3×3 필터 16개가 '획' 을 찾아요
            nn.ReLU(),
            nn.MaxPool2d(2),  # 8×8 → 4×4 (중요한 것만 남기기)
            nn.Conv2d(16, 32, kernel_size=3, padding=1),  # 획을 조합한 '모양' 찾기
            nn.ReLU(),
            nn.MaxPool2d(2),  # 4×4 → 2×2
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),  # 32×2×2 = 128 개를 한 줄로
            nn.Dropout(0.2),  # 학습 때 일부를 꺼서 과적합 방지
            nn.Linear(128, 10),  # 숫자 0~9 점수
        )

    def forward(self, x):
        return self.classifier(self.features(x))


model = DigitCNN().to(device)
print(model)
print("파라미터 수:", sum(p.numel() for p in model.parameters()))

# ── 3. 학습 ─────────────────────────────────────
title("3. 학습")
loss_fn = nn.CrossEntropyLoss()  # 여러 개 중 하나 고르기 → 교차 엔트로피
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)


def evaluate() -> float:
    model.eval()  # Dropout 끄기
    correct = 0
    with torch.no_grad():
        for xb, yb in test_dl:
            pred = model(xb.to(device)).argmax(dim=1)
            correct += (pred.cpu() == yb).sum().item()
    return correct / len(test_ds)


for epoch in range(1, 16):
    model.train()  # Dropout 켜기
    total = 0.0
    for xb, yb in train_dl:  # 미니배치 학습
        xb, yb = xb.to(device), yb.to(device)
        loss = loss_fn(model(xb), yb)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        total += loss.item() * len(xb)
    if epoch % 3 == 0 or epoch == 1:
        print(
            f"epoch {epoch:2d} | 평균 loss {total / len(train_ds):.4f} | 시험 정확도 {evaluate():.3f}"
        )

# ── 4. 틀린 것 들여다보기 ───────────────────────
title("4. 틀린 이미지")
model.eval()
with torch.no_grad():
    xt, yt = test_ds.tensors
    pred = model(xt.to(device)).argmax(dim=1).cpu()
wrong = np.where(pred.numpy() != yt.numpy())[0]
print(f"시험 {len(yt)}장 중 {len(wrong)}장 틀림")
fig, axes = plt.subplots(1, min(6, max(1, len(wrong))), figsize=(9, 2), squeeze=False)
for ax, i in zip(axes[0], wrong[:6]):
    ax.imshow(xt[i, 0], cmap="gray_r")
    ax.set_title(f"정답 {yt[i].item()} / 예측 {pred[i].item()}", fontsize=9)
    ax.axis("off")
fig.tight_layout()
fig.savefig(OUTPUTS / "ch13_wrong.png", dpi=120)
print("저장: outputs/ch13_wrong.png")

# ── 5. 확률로 보기 (softmax) ────────────────────
title("5. softmax 확률")
with torch.no_grad():
    probs = torch.softmax(model(xt[:1].to(device)), dim=1).cpu().numpy()[0]
print("정답:", yt[0].item())
for digit in np.argsort(probs)[::-1][:3]:
    print(f"  {digit}: {probs[digit]:.1%}")
