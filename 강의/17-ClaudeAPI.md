# 17. Claude API — 내 코드에서 Claude 부르기 📡

## 🎯 이 장을 마치면
- `anthropic` SDK 로 **메시지 보내고 답 받기** 를 해요
- 요청(`model · max_tokens · system · messages`) 과 응답(`content · stop_reason · usage`) 의 모양을 읽어요
- **대화 이어가기** (기록을 내가 들고 있기) 를 해요
- **스트리밍** 으로 글자가 나오는 대로 받아요
- ⭐ **구조화 출력** 으로 Pydantic 객체를 바로 받아요
- **effort** 로 생각의 깊이를 조절해요
- 에러를 종류별로 처리하고, **비용** 을 계산하고, **캐싱 · Batch** 로 아껴요

💻 예제: `examples/part4_llm/ch17_claude_api.py`, 공용 도우미 `examples/part4_llm/llm.py`
🧪 테스트: `tests/test_llm_with_real_sdk.py` — 진짜 SDK 를 **가짜 서버** 에 붙여 요청 모양을 검증

---

## 1. 준비

```bash
uv add anthropic                        # 이 저장소엔 이미 들어 있어요
export ANTHROPIC_API_KEY="sk-ant-..."   # 02장. 없으면 예제는 연습 모드로 실행
```

```python
import anthropic

client = anthropic.Anthropic()  # 키는 환경 변수에서 자동으로
```

### 이 과정의 연습 모드

```python
from llm import MODEL, get_client, text_of

client = get_client()  # 키 있으면 진짜 Claude, 없으면 FakeClaude
```

`FakeClaude` 는 진짜 SDK 와 **같은 모양** 의 응답(`content`, `stop_reason`, `usage` …)을 돌려줘요. 그래서 예제 코드는 진짜/가짜를 신경 쓰지 않고 똑같이 쓸 수 있어요. (모바일 과정의 '연습 모드 저장소' 와 같은 아이디어 — **인터페이스가 같으면 갈아 끼울 수 있다**.)

---

## 2. ⭐ 첫 호출

```python
response = client.messages.create(
    model="claude-opus-5-5",  # 어떤 모델
    max_tokens=16000,  # 답변 길이 '상한' (넘으면 잘림)
    messages=[{"role": "user", "content": "파이썬 리스트와 튜플의 차이를 한 문장으로."}],
)

for block in response.content:  # 답은 '블록 목록' 이에요
    if block.type == "text":
        print(block.text)
```

### 요청

| 필드 | 뜻 |
|---|---|
| `model` | 모델 이름 (15장 표) |
| `max_tokens` | **출력** 최대 토큰. 넉넉하게 (긴 답이 잘리지 않게). 아주 긴 출력은 스트리밍 |
| `messages` | 대화 목록. `user` 로 시작, `user`/`assistant` 번갈아 |
| `system` | 역할·규칙 (16장) |
| `tools` | 도구 목록 (18장) |
| `output_config` | effort, 구조화 출력 형식 |

### 응답

```python
response.content  # [TextBlock(type="text", text="..."), ...]  ← thinking·tool_use 블록도 올 수 있음
response.stop_reason  # 왜 멈췄나
response.usage  # input_tokens, output_tokens
response.model  # 실제로 쓴 모델
```

| `stop_reason` | 뜻 | 할 일 |
|---|---|---|
| `end_turn` | 정상 종료 | 답 사용 |
| `max_tokens` | 길이 상한에 걸려 **잘림** | `max_tokens` 늘리기 / 스트리밍 |
| `tool_use` | 도구를 불러 달라는 요청 | 18장 |
| `refusal` | 안전 정책으로 거절 | 사용자에게 안내 (아래 8번) |
| `pause_turn` | 긴 작업 중간 멈춤 (서버 도구) | 이어서 다시 요청 |

> 💡 응답에 `text` 말고 `thinking` 블록이 섞여 올 수 있어서, 이 과정은 `text_of(response)` 로 **text 블록만** 모아요.
> ```python
> def text_of(response): return "".join(b.text for b in response.content if b.type == "text")
> ```

---

## 3. system

```python
client.messages.create(
    model=MODEL,
    max_tokens=16000,
    system="너는 초등학생 눈높이로 설명하는 선생님이야. 비유를 하나 꼭 써.",
    messages=[{"role": "user", "content": "인공지능이 뭐예요?"}],
)
```

---

## 4. ⭐ 대화 이어가기 — 기록은 내가 들고 있는다

```python
class Chat:
    def __init__(self, client, system=None):
        self.client, self.system = client, system
        self.messages = []

    def send(self, text):
        self.messages.append({"role": "user", "content": text})
        response = self.client.messages.create(
            model=MODEL,
            max_tokens=16000,
            messages=self.messages,
            **({"system": self.system} if self.system else {}),
        )
        self.messages.append(
            {"role": "assistant", "content": response.content}
        )  # ⭐ content 통째로
        return text_of(response)


chat = Chat(client)
chat.send("내 이름은 민수야.")
chat.send("내 이름이 뭐라고?")  # 앞의 대화를 '다시 보내서' 기억하는 것처럼 보여요
```

```
2번째 요청의 messages:
  [user: 내 이름은 민수야.] [assistant: 반가워요 민수님] [user: 내 이름이 뭐라고?]
```

> ⚠️ assistant 답을 저장할 때 **text 만 뽑아 저장하지 말고 `response.content` 를 통째로** 넣으세요. 최신 모델은 생각(thinking) 블록 등을 함께 돌려주는데, 이어지는 요청에 그대로 돌려줘야 맥락이 유지돼요. 그리고 **이미 보낸 기록을 고치지 말고 뒤에 덧붙이기만** 하세요.

웹 서비스에서는 이 기록을 **세션별로 서버에** 저장해요 (99장 `Librarian.sessions`).

---

## 5. 스트리밍 — 나오는 대로 받기

```python
with client.messages.stream(
    model=MODEL,
    max_tokens=64000,
    messages=[{"role": "user", "content": "도서관을 주제로 짧은 시를 4줄로 써 줘."}],
) as stream:
    for piece in stream.text_stream:
        print(piece, end="", flush=True)  # 타자 치듯 출력
    final = stream.get_final_message()  # 끝나면 전체 응답 (usage 등)
```

| 일반 호출 | 스트리밍 |
|---|---|
| 답이 **다 만들어질 때까지** 기다림 | **첫 글자부터** 바로 보여 줌 → 사용자가 덜 지루함 |
| 긴 출력은 시간 초과 위험 | 긴 출력(큰 `max_tokens`)에 권장 |

---

## 6. ⭐ 구조화 출력 — Pydantic 객체로 받기

16장에서 "JSON 으로 답해" 는 가끔 깨진다고 했죠. **스키마를 넘기면 그 모양이 보장** 돼요.

```python
from pydantic import BaseModel


class BookInfo(BaseModel):
    title: str
    author: str
    year: int
    genres: list[str]


response = client.messages.parse(
    model=MODEL,
    max_tokens=16000,
    messages=[
        {
            "role": "user",
            "content": "이 문장에서 책 정보를 뽑아 줘: '이도윤이 2024년에 낸 SF 겸 로봇 소설 '기계는 꿈을 꾸는가'",
        }
    ],
    output_format=BookInfo,
)
book = (
    response.parsed_output
)  # BookInfo(title='기계는 꿈을 꾸는가', author='이도윤', year=2024, genres=['SF', '로봇'])
book.year + 1  # 이미 int — 파싱·검증 끝
```

SDK 가 `BookInfo` 를 **JSON 스키마** 로 바꿔 요청의 `output_config.format` 에 넣어 보내요 (테스트 `test_structured_output_sends_schema_and_parses` 가 확인).

| 쓰임 | 예 |
|---|---|
| 정보 추출 | 영수증 → 금액·날짜, 이력서 → 이름·경력 |
| 분류 | 리뷰 → `Literal["긍정","부정","중립"]` |
| 데이터 만들기 | 퀴즈 문제 목록 |

---

## 7. effort — 얼마나 깊이 생각할까

최신 Claude 는 답하기 전에 **스스로 생각** 해요 (adaptive thinking). 그 깊이를 `effort` 로 조절해요.

```python
client.messages.create(
    model=MODEL,
    max_tokens=16000,
    output_config={"effort": "low"},  # low | medium | high | xhigh | max
    messages=[{"role": "user", "content": "17 × 24 는?"}],
)
```

| effort | 언제 | 비용·속도 |
|---|---|---|
| `low` | 간단한 질문, 분류, 짧은 대화 | 싸고 빠름 |
| `medium` | 일반 작업 (Opus 5.5 의 기본값) | |
| `high` / `xhigh` | 코딩, 복잡한 분석, 여러 단계 에이전트 | |
| `max` | 정답이 비용보다 훨씬 중요할 때 | 비싸고 느림 |

> 💡 옛날 자료의 `thinking={"type": "enabled", "budget_tokens": ...}` 이나 `temperature` 는 최신 모델에서 **에러** 가 나요. 생각의 양은 `effort` 로 조절해요.

---

## 8. 에러 처리

```python
try:
    response = client.messages.create(...)
except anthropic.AuthenticationError:  # 401: 키가 틀림
    ...
except anthropic.RateLimitError:  # 429: 너무 많이 요청
    ...
except anthropic.BadRequestError as e:  # 400: 요청 형식 오류 (e.message 확인)
    ...
except anthropic.APIStatusError as e:  # 그 밖의 HTTP 에러 (e.status_code)
    ...
except anthropic.APIConnectionError:  # 인터넷 문제
    ...

if response.stop_reason == "refusal":  # 에러가 아니라 '정상 응답' 으로 와요
    ...
if response.stop_reason == "max_tokens":  # 잘린 답
    ...
```

- **구체적인 에러부터** 잡아요 (위에서 아래로). `APIStatusError` 가 나머지를 받아요.
- SDK 는 429·5xx·연결 오류를 **자동으로 2번 재시도** 해요 (`max_retries` 로 조절).
- 예제 8번 구역은 **일부러 틀린 키** 로 불러 `AuthenticationError` 처리를 보여 줘요.

---

## 9. 비용 보기와 아끼기

```python
u = response.usage
dollars = u.input_tokens / 1e6 * 4.00 + u.output_tokens / 1e6 * 20.00  # Opus 5.5
```

| 방법 | 어떻게 | 효과 |
|---|---|---|
| **짧게 답하게** | "세 문장으로", 적당한 `max_tokens` | 출력이 비싸니까 효과 큼 |
| **effort 낮추기** | 간단한 일은 `low` | 생각 토큰 절약 |
| **프롬프트 캐싱** | 반복되는 긴 앞부분(시스템 프롬프트·문서)을 캐시 | 캐시에서 읽는 부분은 훨씬 쌈 (Opus 5.5: 입력 $4 → 캐시 읽기 $0.20) |
| **Batch API** | 급하지 않은 대량 요청을 모아서 | 약 50% 할인 |
| **모델 고르기** | 사람이 직접 비교해서 결정 | Haiku 는 Opus 의 1/4 |

```python
# 프롬프트 캐싱: 요청 최상위에 cache_control 한 줄
client.messages.create(
    model=MODEL,
    max_tokens=16000,
    cache_control={"type": "ephemeral"},  # 앞부분(system, 긴 문서)을 자동으로 캐시
    system=긴_도서관_규정_문서,
    messages=[{"role": "user", "content": "연장은 몇 번?"}],
)
# response.usage.cache_read_input_tokens 가 0 보다 크면 캐시에서 읽은 것
```

> ⚠️ 캐시는 **앞부분이 한 글자라도 바뀌면** 깨져요. 시스템 프롬프트에 현재 시각 같은 '매번 바뀌는 값' 을 넣지 마세요.

---

## 10. 토큰 세기 · 모델 목록

```python
client.messages.count_tokens(model=MODEL, messages=[...]).input_tokens  # 보내기 전에 세기 (15장)
for m in client.models.list():  # 쓸 수 있는 모델
    print(m.id)
```

---

## 😱 자주 하는 실수

| 실수 | 증상 | 해결 |
|---|---|---|
| `response.content` 를 문자열로 생각 | `'list' object has no attribute ...` | 블록 목록 → `text_of` |
| `response.content[0].text` 고정 | 첫 블록이 thinking 이면 에러 | `type == "text"` 인 블록 찾기 |
| assistant 기록에 text 만 저장 | 이어지는 대화에서 맥락 손실 | **`response.content` 통째로** |
| `max_tokens` 를 너무 작게 | 답이 중간에 잘림 (`max_tokens`) | 넉넉히 + stop_reason 확인 |
| `temperature`, `budget_tokens` 사용 | 400 BadRequest | effort 사용 |
| 키를 코드에 | 유출 | 환경 변수 |
| 에러 처리 없음 | 429 한 번에 서비스 다운 | 에러 처리 + 사용자 안내 |
| 시스템 프롬프트에 매번 바뀌는 값 | 캐시가 안 됨 | 바뀌는 값은 뒤쪽(messages)으로 |

---

## ✏️ 연습문제

**1.** `Chat` 에 `reset()` (대화 지우기) 와 `token_total` (지금까지 쓴 입력+출력 토큰 합계) 을 추가하세요.

<details>
<summary>정답 보기</summary>

```python
def __init__(...):
    ...; self.token_total = 0
def send(self, text):
    ...
    self.token_total += response.usage.input_tokens + response.usage.output_tokens
def reset(self):
    self.messages.clear()
```
대화가 길어질수록 매 요청의 `input_tokens` 가 커지는 걸 볼 수 있어요.
</details>

**2.** 리뷰 감정 분석을 구조화 출력으로 만드세요: `sentiment: Literal["긍정","부정","중립"]`, `score: int` (1~5), `reason: str`.

<details>
<summary>정답 보기</summary>

```python
from typing import Literal


class Review(BaseModel):
    sentiment: Literal["긍정", "부정", "중립"]
    score: int
    reason: str


r = client.messages.parse(
    model=MODEL,
    max_tokens=16000,
    output_format=Review,
    messages=[{"role": "user", "content": f"<review>{text}</review>\n위 리뷰를 분석해."}],
).parsed_output
```
</details>

**3.** 스트리밍하면서 글자 수를 세고, 끝나면 `get_final_message().usage.output_tokens` 와 비교해 보세요.

<details>
<summary>정답 보기</summary>

```python
chars = 0
with client.messages.stream(...) as stream:
    for piece in stream.text_stream:
        chars += len(piece)
    tokens = stream.get_final_message().usage.output_tokens
print(chars, tokens)
```
글자 수와 토큰 수가 다르다는 걸 확인할 수 있어요 (15장).
</details>

**4.** 예제 8번처럼 일부러 에러를 일으켜 보세요: ① 없는 모델 이름 ② `max_tokens=5`.

<details>
<summary>정답 보기</summary>

① `NotFoundError`(404) 또는 `BadRequestError` — 모델 이름 확인 ② 에러가 아니라 `stop_reason == "max_tokens"` 로 **잘린 답** 이 와요. 둘 다 처리해야 해요.
</details>

---

## ✅ 정리
- `client.messages.create(model, max_tokens, messages, system?)` → `content`(블록 목록) · `stop_reason` · `usage`
- 답 꺼내기는 **text 블록만** (`text_of`)
- 대화 = **기록을 내가 들고 매번 보내기**, assistant 는 `response.content` 통째로
- **스트리밍**(`messages.stream` → `text_stream` → `get_final_message`)
- ⭐ **구조화 출력**(`messages.parse` + Pydantic → `parsed_output`)
- 생각 깊이는 **effort**, 에러는 **종류별**, `refusal`·`max_tokens` 도 확인
- 아끼기: 짧게 · effort · **캐싱** · **Batch**

---

👈 이전: [16. 프롬프트 엔지니어링](16-프롬프트엔지니어링.md) · 👉 다음: [18. 도구 사용](18-도구사용.md)
