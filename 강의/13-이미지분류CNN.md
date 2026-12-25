# 13. 이미지 분류 — CNN 으로 손글씨 숫자 맞히기 🖼️

## 🎯 이 장을 마치면
- 컴퓨터에게 이미지가 **숫자 격자** 라는 걸 알아요
- **합성곱(Conv) · 풀링(Pool)** 이 무엇을 하는지 그림으로 설명해요
- `Dataset` · **`DataLoader`(미니배치)** 로 데이터를 공급해요
- 다중 분류의 **softmax + 교차 엔트로피** 를 써요
- 학습 → 평가 → **틀린 것 들여다보기** 까지 한 사이클을 돌려요

💻 예제: `examples/part3_dl/ch13_cnn_digits.py` → `outputs/ch13_wrong.png`
📁 데이터: scikit-learn 내장 **손글씨 숫자 1,797장 (8×8 픽셀)** — 인터넷 다운로드 없음

---

## 1. 이미지 = 숫자 격자

```
첫 이미지(숫자 0):         실제 값 (0=흰색 ~ 16=검정)
  ▒██                      [ 0  0  5 13  9  1  0  0]
  ████▒                    [ 0  0 13 15 10 15  5  0]
  █  █▒                    [ 0  3 15  2  0 11  8  0]
 ▒█  ▒▒                    ...
```

| 이미지 | shape |
|---|---|
| 흑백 8×8 | `(8, 8)` |
| 컬러 224×224 | `(3, 224, 224)` — 빨강·초록·파랑 3장 (**채널**) |
| 흑백 64장 묶음 (CNN 입력) | `(64, 1, 8, 8)` = (개수, 채널, 높이, 너비) |

```python
images = digits.images / 16.0  # 0~16 → 0~1 정규화 (학습이 안정적)
x = torch.tensor(images, dtype=torch.float32).unsqueeze(1)  # (N, 8, 8) → (N, 1, 8, 8) 채널 추가
```

---

## 2. 왜 그냥 신경망(Linear)이 아니라 CNN 인가?

| `nn.Linear` 로 픽셀 64개를 한 줄로 | CNN |
|---|---|
| 픽셀의 **위치 관계** 를 버림 (옆 픽셀인지 모름) | 주변 픽셀을 **묶어서** 봄 |
| 숫자가 한 칸만 옆으로 가도 완전히 다른 입력 | 위치가 조금 달라도 같은 **모양** 을 찾음 |
| 224×224 컬러면 입력 15만 개 × 뉴런 수 = 가중치 폭발 | 작은 필터를 **재사용** → 가중치 적음 |

---

## 3. ⭐ 합성곱 — 작은 돋보기로 훑기

```
입력 이미지                 3×3 필터 (학습으로 정해짐)      결과 (특징 지도)
┌─────────────┐            ┌─────────┐
│ 0  0  9  9  │            │ -1  1  0 │       "세로 획이 있는 곳"
│ 0  0  9  9  │   ⊛        │ -1  1  0 │  ──▶   에서 큰 값
│ 0  0  9  9  │            │ -1  1  0 │
└─────────────┘            └─────────┘
  필터를 한 칸씩 옮기며 '겹치는 칸끼리 곱해서 더하기'
```

> 🔍 **비유**: "세로 획 찾는 돋보기", "동그라미 찾는 돋보기" 를 16개 들고 이미지를 훑는 거예요. 어떤 돋보기를 만들지는 **학습이 정해요**.

```python
nn.Conv2d(1, 16, kernel_size=3, padding=1)
#        입력채널 1 → 필터 16개(= 출력 채널 16), 3×3, 가장자리를 0 으로 한 칸 채워 크기 유지
```

## 4. 풀링 — 중요한 것만 남기고 줄이기

```
2×2 최대 풀링
┌────┬────┐
│1  3│2  0│       ┌───┬───┐
│5  2│1  4│  ──▶  │ 5 │ 4 │   각 2×2 칸에서 가장 큰 값만
├────┼────┤       ├───┼───┤   → 크기 절반, 위치가 조금 달라도 괜찮아짐
│0  1│7  2│       │ 1 │ 7 │
│1  0│3  1│       └───┴───┘
```

## 5. 우리 모델 구조

```
입력 (1, 8, 8)
 → Conv 3×3 ×16 → ReLU → MaxPool  ⇒ (16, 4, 4)   획 찾기
 → Conv 3×3 ×32 → ReLU → MaxPool  ⇒ (32, 2, 2)   획을 조합한 모양 찾기
 → Flatten                         ⇒ 128
 → Dropout(0.2)                                  과적합 방지
 → Linear 128 → 10                 ⇒ 숫자 0~9 의 점수(logits)
```

```python
class DigitCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 16, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(16, 32, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
        )
        self.classifier = nn.Sequential(nn.Flatten(), nn.Dropout(0.2), nn.Linear(128, 10))

    def forward(self, x):
        return self.classifier(self.features(x))
```

파라미터 수 **6,090개** 로 손글씨를 96% 넘게 맞혀요.

---

## 6. DataLoader — 미니배치로 나눠 먹이기

```python
train_ds = TensorDataset(X_train_tensor, y_train_tensor)
train_dl = DataLoader(train_ds, batch_size=64, shuffle=True)

for xb, yb in train_dl:  # 64장씩, 매 epoch 마다 섞어서
    ...
```

| 방식 | 한 번 수정에 쓰는 데이터 | 특징 |
|---|---|---|
| 전체 (8·12장) | 전부 | 정확하지만 데이터가 크면 메모리 부족 |
| ⭐ **미니배치** | 32~256개 | 빠르고, 약간의 흔들림이 오히려 과적합을 막음. **표준** |
| 하나씩 | 1개 | 너무 흔들림 |

> 📏 **epoch** = 전체 데이터를 한 바퀴, **step(iteration)** = 배치 하나로 한 번 수정. 1437장 / 64 = 약 23 step 이 1 epoch.

---

## 7. ⭐ 다중 분류 — softmax + 교차 엔트로피

```
모델 출력 (logits)       softmax (합이 1 인 확률)
 0: -1.2                  0:  1.0%
 5:  3.1        ──▶       5: 87.8%    ← 가장 큰 것을 정답으로 (argmax)
 9:  0.7                  9:  7.7%
 ...                      ...
```

```python
loss_fn = nn.CrossEntropyLoss()  # 안에 softmax 가 들어 있어요 → 모델 끝에 softmax 넣지 않기!
pred = model(xb).argmax(dim=1)  # 예측 = 점수가 가장 큰 클래스
probs = torch.softmax(model(x), dim=1)  # 확률이 필요할 때만
```

---

## 8. 학습과 평가

```python
for epoch in range(1, 16):
    model.train()  # Dropout 켜기
    for xb, yb in train_dl:
        xb, yb = xb.to(device), yb.to(device)
        loss = loss_fn(model(xb), yb)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()


def evaluate():
    model.eval()  # Dropout 끄기
    with torch.no_grad():
        ...
```

```
epoch  1 | 평균 loss 2.2712 | 시험 정확도 0.617
epoch  6 | 평균 loss 0.7724 | 시험 정확도 0.872
epoch 12 | 평균 loss 0.2677 | 시험 정확도 0.944
epoch 15 | 평균 loss 0.1962 | 시험 정확도 0.964
시험 360장 중 13장 틀림
```

## 9. 틀린 것 들여다보기 — 가장 많이 배우는 단계

![틀린 이미지](../docs/images/ch13_wrong.png)

사람이 봐도 헷갈리는 글씨가 대부분이에요. 이렇게 **오답 노트** 를 보면 "데이터가 더 필요한가? 라벨이 틀렸나? 모델이 약한가?" 를 판단할 수 있어요.

---

## 10. 더 큰 세계로

| 데이터 | 크기 | 쓰는 모델 |
|---|---|---|
| 이 예제 (digits) | 8×8 흑백 1,797장 | 작은 CNN |
| MNIST | 28×28 흑백 7만 장 | CNN (99%+) |
| ImageNet | 컬러 1,400만 장, 1,000종 | ResNet, Vision Transformer |

> 💡 실무에선 처음부터 학습하지 않고 **이미 큰 데이터로 학습된 모델을 가져와 조금만 더 학습** 해요 (**전이 학습 / 파인튜닝**). LLM 도 같은 방식이에요 (15장).

---

## 😱 자주 하는 실수

| 실수 | 증상 | 해결 |
|---|---|---|
| 채널 차원 없음 `(N, 8, 8)` | `Expected 4D input` | `unsqueeze(1)` → `(N, 1, 8, 8)` |
| 모델 끝에 softmax + CrossEntropyLoss | 학습이 느리고 이상함 | softmax 빼기 (손실 안에 있음) |
| 라벨이 float | `expected scalar type Long` | 라벨은 정수 `torch.long` |
| `Flatten` 뒤 Linear 입력 크기 틀림 | `mat1 and mat2 shapes cannot be multiplied` | 중간 shape 출력해서 계산 (`32×2×2=128`) |
| 평가 때 `model.eval()` 안 함 | 정확도가 매번 달라짐 | eval + no_grad |
| 픽셀 정규화 안 함 | 학습이 느리거나 불안정 | 0~1 또는 평균 0 |

---

## ✏️ 연습문제

> 📝 **직접 풀고 자동 채점까지:** 빈 과제 파일 [`homework/hw12_torch.py`](../homework/hw12_torch.py) → `uv run pytest homework -k hw12` ([과제 하는 법](../과제하는법.md))

**1.** `(16, 4, 4)` 를 Flatten 하면 몇 개? 두 번째 Conv 의 출력 채널을 64 로 바꾸면 Linear 의 입력 크기는?

<details>
<summary>정답 보기</summary>

16×4×4 = 256. 두 번째 Conv 를 64 채널로 바꾸면 마지막 특징은 (64, 2, 2) → 256 이라 `nn.Linear(256, 10)`.
</details>

**2.** Conv 층을 모두 빼고 `Flatten → Linear(64, 64) → ReLU → Linear(64, 10)` 으로 바꿔 정확도를 비교해 보세요.

<details>
<summary>정답 보기</summary>

8×8 처럼 아주 작은 이미지에서는 이것도 꽤 잘 돼요(90% 이상). 차이는 **큰 이미지** 에서 커져요 — 위치 관계를 아는 CNN 이 훨씬 적은 가중치로 잘해요.
</details>

**3.** `batch_size` 를 8 과 512 로 바꿔 보세요. 속도와 정확도가 어떻게 달라지나요?

<details>
<summary>정답 보기</summary>

8: epoch 당 step 이 많아 느리지만 적은 epoch 에도 잘 배움(흔들림 큼). 512: 빠르지만 epoch 당 수정 횟수가 3번뿐이라 같은 epoch 에서는 덜 배워요(학습률을 키우거나 epoch 를 늘려야 해요).
</details>

**4.** 틀린 이미지 중 하나를 골라 softmax 상위 3개 확률을 출력하세요. 모델이 '확신하고 틀렸나', '헷갈렸나'?

<details>
<summary>정답 보기</summary>

```python
i = wrong[0]
with torch.no_grad():
    p = torch.softmax(model(xt[i : i + 1].to(device)), dim=1).cpu()[0]
print(p.topk(3))
```
1등 확률이 50% 근처면 헷갈린 것, 90% 이상인데 틀렸으면 '확신하고 틀린' 것 — 라벨이 잘못됐을 수도 있어요.
</details>

---

## ✅ 정리
- 이미지 = **(채널, 높이, 너비)** 숫자 격자, 배치는 `(N, C, H, W)`
- **Conv**(작은 필터로 모양 찾기) → **ReLU** → **Pool**(줄이기) 반복 → Flatten → Linear
- **DataLoader** 로 미니배치 + shuffle. epoch ≠ step
- 다중 분류: **CrossEntropyLoss**(softmax 내장), 예측은 **argmax**
- 학습은 `train()`, 평가는 `eval()+no_grad()`, 그리고 **오답 노트**

---

👈 이전: [12. PyTorch 기초](12-PyTorch기초.md) · 👉 다음: [14. 텍스트와 임베딩](14-텍스트와임베딩.md)
