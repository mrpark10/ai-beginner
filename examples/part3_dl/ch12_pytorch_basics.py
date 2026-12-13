"""12장 — PyTorch 기초: 텐서 · 자동 미분 · 모델 · 학습 루프.

11장에서 손으로 한 미분을 PyTorch 가 자동으로 해 줍니다.
실행: uv run examples/part3_dl/ch12_pytorch_basics.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import torch
from torch import nn

from common import title

torch.manual_seed(0)

# ── 1. 텐서 = GPU 도 쓸 수 있는 NumPy 배열 ──────
title("1. 텐서")
t = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
print(t, t.shape, t.dtype)
print("곱:", (t * 2).tolist(), "행렬곱:", (t @ t).tolist())
print("NumPy 로:", t.numpy().tolist(), "다시 텐서로:", torch.from_numpy(t.numpy()).shape)

device = (
    "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
)
print("사용할 장치:", device, "(Mac=mps, NVIDIA=cuda, 없으면 cpu)")

# ── 2. 자동 미분 (autograd) ─────────────────────
title("2. 자동 미분")
x = torch.tensor(3.0, requires_grad=True)  # '이 값으로 미분해 줘'
y = x**2 + 2 * x  # y = x² + 2x
y.backward()  # dy/dx 계산
print(f"x=3 에서 dy/dx = {x.grad.item()} (손으로: 2x + 2 = 8)")

# ── 3. 학습 루프 직접 쓰기 (선형 회귀) ──────────
title("3. 학습 루프")
X = torch.rand(100, 1) * 10
Y = 5 * X + 40 + torch.randn(100, 1) * 3  # 8장과 같은 '공부 시간 → 점수'

model = nn.Linear(1, 1)  # y = wx + b 를 담은 층
loss_fn = nn.MSELoss()
optimizer = torch.optim.SGD(model.parameters(), lr=0.01)

for epoch in range(1001):
    pred = model(X)  # 1) 예측
    loss = loss_fn(pred, Y)  # 2) 손실
    optimizer.zero_grad()  # 3) 지난 기울기 지우기 (안 하면 계속 쌓여요!)
    loss.backward()  # 4) 기울기 계산
    optimizer.step()  # 5) 가중치 수정
    if epoch % 250 == 0:
        print(f"epoch {epoch:4d} loss {loss.item():8.2f}")
w, b = model.weight.item(), model.bias.item()
print(f"찾은 규칙: 점수 ≈ {w:.2f} × 시간 + {b:.2f}")

# ── 4. nn.Module 로 내 모델 만들기 (XOR) ────────
title("4. nn.Module — XOR 다시 풀기")


class XorNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(2, 8),
            nn.ReLU(),
            nn.Linear(8, 1),
        )

    def forward(self, x):  # 순전파만 쓰면 역전파는 자동
        return self.layers(x)


xor_x = torch.tensor([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]])
xor_y = torch.tensor([[0.0], [1.0], [1.0], [0.0]])
net = XorNet()
opt = torch.optim.Adam(net.parameters(), lr=0.05)
loss_fn = nn.BCEWithLogitsLoss()  # 시그모이드 + 이진 교차 엔트로피를 한 번에 (더 안정적)
for _ in range(500):
    loss = loss_fn(net(xor_x), xor_y)
    opt.zero_grad()
    loss.backward()
    opt.step()
with torch.no_grad():  # 예측할 땐 기울기 계산을 꺼서 빠르게
    probs = torch.sigmoid(net(xor_x)).ravel()
print("예측 확률:", probs.numpy().round(3), "정답:", xor_y.ravel().numpy())
print("파라미터 수:", sum(p.numel() for p in net.parameters()))

# ── 5. 저장하고 불러오기 ────────────────────────
title("5. 저장 · 불러오기")
from common import OUTPUTS

OUTPUTS.mkdir(exist_ok=True)
path = OUTPUTS / "xor_net.pt"
torch.save(net.state_dict(), path)  # 가중치만 저장 (권장)
loaded = XorNet()
loaded.load_state_dict(torch.load(path))
loaded.eval()
with torch.no_grad():
    print("불러온 모델 예측:", torch.sigmoid(loaded(xor_x)).ravel().numpy().round(3))
