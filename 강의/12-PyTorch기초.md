# 12. PyTorch 기초 — 자동 미분과 학습 루프 🔥

## 🎯 이 장을 마치면
- **텐서** 를 만들고 NumPy 와 오가요
- **autograd(자동 미분)** 로 11장의 손 계산 역전파를 한 줄로 해요
- ⭐ **학습 루프 5단계** 를 외워요 (예측 → 손실 → 기울기 초기화 → 역전파 → 수정)
- `nn.Module` 로 내 모델 클래스를 만들어요
- 장치(**cpu · mps · cuda**) 를 고르고, 모델을 **저장 · 불러오기** 해요

💻 예제: `examples/part3_dl/ch12_pytorch_basics.py`

🧮 수학 준비물: [M4 연쇄법칙과 autograd 검산](M4-미분.md) · [M3 nn.Linear 의 정체](M3-행렬.md)

---

## 1. 왜 PyTorch?

| 11장 (NumPy) | PyTorch |
|---|---|
| 역전파 공식을 **손으로** 유도 | `loss.backward()` 한 줄 |
| CPU 만 | **GPU** (Mac 의 mps, NVIDIA 의 cuda) |
| 층을 직접 행렬로 | `nn.Linear`, `nn.Conv2d` … 부품 제공 |
| 최적화 직접 | `torch.optim.Adam` 등 |

> 💡 연구·산업에서 가장 많이 쓰는 딥러닝 프레임워크예요. Claude 같은 LLM 연구에도 쓰여요.

---

## 2. 텐서 = GPU 도 쓰는 NumPy 배열

```python
import torch

t = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
t.shape, t.dtype  # torch.Size([2, 2]) torch.float32
t * 2, t @ t  # NumPy 와 같은 문법
t.numpy()  # → NumPy
torch.from_numpy(arr)  # NumPy → 텐서
```

| NumPy | PyTorch |
|---|---|
| `np.array` | `torch.tensor` |
| `a.shape` | `t.shape` (`t.size()`) |
| `a.reshape` | `t.reshape` / `t.view` |
| `a[None]`, `expand_dims` | `t.unsqueeze(0)` |
| float64 기본 | **float32** 기본 (딥러닝은 32비트로 충분하고 빠름) |

### 장치 고르기

```python
device = (
    "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
)
model = model.to(device)  # 모델을 장치로
x = x.to(device)  # 데이터도 '같은' 장치로!
```

---

## 3. ⭐ autograd — 미분을 자동으로

```python
x = torch.tensor(3.0, requires_grad=True)  # "x 로 미분해 줘"
y = x**2 + 2 * x  # 계산하면서 '계산 그래프' 를 기록
y.backward()  # 거꾸로 따라가며 미분
x.grad  # tensor(8.)   (손으로: 2x + 2 = 8)
```

```
계산 그래프 (PyTorch 가 몰래 기록)
  x ──▶ x² ──┐
             ├─▶ + ──▶ y        backward(): y 에서 x 까지 연쇄 법칙을 자동 적용
  x ──▶ 2x ──┘
```

11장에서 손으로 쓴 `dW2 = h.T @ d_out ...` 를 PyTorch 가 전부 대신 해 줘요.

---

## 4. ⭐ 학습 루프 5단계 — 이것만 외우면 돼요

```python
model = nn.Linear(1, 1)  # y = wx + b
loss_fn = nn.MSELoss()
optimizer = torch.optim.SGD(model.parameters(), lr=0.01)

for epoch in range(1001):
    pred = model(X)  # 1) 예측 (순전파)
    loss = loss_fn(pred, Y)  # 2) 손실
    optimizer.zero_grad()  # 3) 지난 기울기 지우기  ← 빼먹으면 기울기가 계속 쌓여요!
    loss.backward()  # 4) 역전파 (기울기 계산)
    optimizer.step()  # 5) 가중치 수정
```

```
epoch    0 loss  5001.71
epoch  500 loss     9.45
epoch 1000 loss     7.13
찾은 규칙: 점수 ≈ 4.83 × 시간 + 40.78       ← 8장과 같은 문제, 같은 답
```

| 8장 NumPy | 12장 PyTorch |
|---|---|
| `pred = w * x + b` | `pred = model(X)` |
| `loss = ((pred - y)**2).mean()` | `loss = loss_fn(pred, Y)` |
| `grad_w = 2 * (error * x).mean()` | `loss.backward()` |
| `w -= lr * grad_w` | `optimizer.step()` |

---

## 5. nn.Module — 내 모델 만들기

```python
from torch import nn


class XorNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(  # 부품을 순서대로
            nn.Linear(2, 8),  # 입력 2 → 은닉 8
            nn.ReLU(),  # 활성화
            nn.Linear(8, 1),  # 은닉 8 → 출력 1
        )

    def forward(self, x):  # 순전파만 쓰면 역전파는 자동
        return self.layers(x)


net = XorNet()
opt = torch.optim.Adam(net.parameters(), lr=0.05)
loss_fn = nn.BCEWithLogitsLoss()  # 시그모이드 + 이진 교차 엔트로피를 한 번에
```

```
예측 확률: [0. 1. 1. 0.] 정답: [0. 1. 1. 0.]
파라미터 수: 33          (2×8 + 8) + (8×1 + 1) = 24 + 9 = 33
```

### 자주 쓰는 부품

| 부품 | 하는 일 | 장 |
|---|---|---|
| `nn.Linear(입력, 출력)` | `x @ W + b` (완전 연결층) | 11·12 |
| `nn.ReLU()` | 활성화 | 11 |
| `nn.Conv2d`, `nn.MaxPool2d` | 이미지 특징 찾기 | 13 |
| `nn.Embedding(개수, 차원)` | 번호 → 벡터 | 14 |
| `nn.Dropout(p)` | 학습 중 일부 끄기 (과적합 방지) | 13 |
| `nn.CrossEntropyLoss` | 다중 분류 손실 (softmax 포함) | 13·14 |
| `nn.BCEWithLogitsLoss` | 이진 분류 손실 (시그모이드 포함) | 12 |

### 옵티마이저

| | 특징 |
|---|---|
| `SGD` | 8장 경사하강법 그대로. 단순 |
| ⭐ `Adam` | 파라미터마다 걸음 크기를 알아서 조절. **기본값으로 추천** (lr=1e-3 부터) |

> 💡 `BCEWithLogitsLoss` 는 모델 출력에 **시그모이드를 씌우지 않은 값**(logits) 을 받아요. 그래서 모델 마지막에 시그모이드를 넣지 않고, 확률이 필요할 때만 `torch.sigmoid(net(x))` 해요. 숫자 계산이 더 안정적이에요 (11장의 `log(0)` 문제 해결).

---

## 6. 예측할 때 — eval · no_grad

```python
net.eval()  # Dropout 등 '학습용 동작' 끄기
with torch.no_grad():  # 기울기 기록 끄기 (빠르고 메모리 절약)
    probs = torch.sigmoid(net(xor_x))
```

| | 학습 | 예측 |
|---|---|---|
| 모드 | `model.train()` | `model.eval()` |
| 기울기 | 기록 | `torch.no_grad()` |

---

## 7. 저장 · 불러오기

```python
torch.save(net.state_dict(), "outputs/xor_net.pt")  # 가중치만 저장 (권장)

loaded = XorNet()  # 같은 구조를 먼저 만들고
loaded.load_state_dict(torch.load("outputs/xor_net.pt"))
loaded.eval()
```

> ⚠️ 남이 준 `.pt` 파일은 함부로 열지 마세요. 파이썬 객체를 통째로 불러오는 방식은 악성 코드를 실행할 수 있어요 (최신 PyTorch 는 `torch.load` 가 기본으로 안전 모드예요).

---

## 😱 자주 하는 실수

| 실수 | 증상 | 해결 |
|---|---|---|
| `optimizer.zero_grad()` 빼먹음 | 손실이 이상하게 튐 | 루프마다 꼭 |
| 모델은 mps, 데이터는 cpu | `Expected all tensors to be on the same device` | 둘 다 `.to(device)` |
| `float64` 데이터 | `expected scalar type Float but found Double` | `torch.tensor(x, dtype=torch.float32)` |
| 출력에 시그모이드 + `BCEWithLogitsLoss` | 시그모이드가 두 번 | 모델 끝엔 시그모이드 빼기 |
| 예측 때 `eval()` 안 함 | Dropout 이 켜져서 결과가 매번 다름 | `model.eval()` |
| `loss` 를 리스트에 그대로 저장 | 메모리가 계속 늘어남 | `loss.item()` (숫자만) |

---

## ✏️ 연습문제

> 📝 **직접 풀고 자동 채점까지:** 빈 과제 파일 [`homework/hw12_torch.py`](../homework/hw12_torch.py) → `uv run pytest homework -k hw12` ([과제 하는 법](../과제하는법.md))

**1.** `x = torch.tensor(2.0, requires_grad=True)` 에서 `y = 3 * x ** 3` 의 기울기는?

<details>
<summary>정답 보기</summary>

```python
y = 3 * x**3
y.backward()
x.grad  # tensor(36.)  (9x² = 36)
```
</details>

**2.** 선형 회귀 예제의 `SGD` 를 `Adam(lr=0.1)` 로 바꿔 보세요. 몇 epoch 만에 손실이 10 아래로 내려가나요?

<details>
<summary>정답 보기</summary>

루프 안에서 `if loss.item() < 10: print(epoch); break` 를 넣어 비교해요. 문제마다 다르지만 Adam 은 학습률에 덜 민감해서 시작이 빠른 경우가 많아요.
</details>

**3.** `XorNet` 의 은닉층을 `Linear(2, 16) → ReLU → Linear(16, 16) → ReLU → Linear(16, 1)` 로 바꾸고 파라미터 수를 계산한 뒤 코드로 확인하세요.

<details>
<summary>정답 보기</summary>

(2×16+16) + (16×16+16) + (16×1+1) = 48 + 272 + 17 = **337**.
`sum(p.numel() for p in net.parameters())` 로 확인.
</details>

**4.** 아래 코드의 버그 두 개를 찾으세요.
```python
for epoch in range(100):
    pred = model(X)
    loss = loss_fn(pred, Y)
    loss.backward()
    optimizer.step()
    history.append(loss)
```

<details>
<summary>정답 보기</summary>

① `optimizer.zero_grad()` 가 없어서 기울기가 계속 쌓여요. ② `history.append(loss)` 는 계산 그래프까지 붙잡아 메모리가 새요 → `loss.item()`.
</details>

---

## ✅ 정리
- **텐서** = GPU 도 되는 NumPy (기본 float32), 장치는 모델·데이터 **같게**
- **autograd**: `requires_grad` → 계산 → `backward()` → `.grad`
- ⭐ 학습 루프: **예측 → 손실 → zero_grad → backward → step**
- `nn.Module` + `forward`, 부품(`Linear`, `ReLU`, …), 옵티마이저는 **Adam**
- 예측은 **`eval()` + `no_grad()`**, 저장은 **`state_dict`**

---

👈 이전: [11. 신경망의 원리](11-신경망의원리.md) · 👉 다음: [13. 이미지 분류 CNN](13-이미지분류CNN.md)
