# 25. Claude 제품 지도와 Claude Code — AI 와 같이 개발하기 🧑‍💻🤖

> 17 ~ 20장에서는 **Claude API 로 우리가 AI 를 부르는 프로그램** 을 만들었어요.
> 이 장은 반대예요. **Claude 가 우리 컴퓨터에서 같이 코딩하는 도구 (Claude Code)** 를 제대로 쓰는 법이에요.
> 개발자의 AX(23장 §9) 가 바로 여기서 시작돼요.

## 🎯 이 장을 마치면
- Claude 를 쓰는 **네 가지 길** (앱 · Claude Code · API · Agent SDK)을 구분해요
- Claude Code 를 설치하고 **기본 사용법 · 권한 · Plan 모드** 를 알아요
- ⭐ **CLAUDE.md** 로 프로젝트 규칙을 알려 줘요
- **설정 파일 · 커스텀 명령 · 서브에이전트 · 훅 · MCP · 플러그인** 이 각각 뭔지 알아요
- 직접 만든 **훅** 으로 위험한 명령을 실행 전에 막아요

💻 예제: `examples/part5_ax/ch25_hook_guard.py` · 이 저장소의 `CLAUDE.md`

> 📌 Claude Code 는 업데이트가 아주 잦아요. 명령 이름 · 메뉴가 바뀔 수 있으니 막히면 `/help` 와 [공식 문서](https://docs.claude.com) 를 확인하세요. 이 장은 **바뀌지 않는 개념** 위주로 설명해요.

---

## 1. Claude 를 쓰는 네 가지 길 🗺️

```
                    누가 쓰나?                     무엇을 하나?
 ┌────────────────┬─────────────────────┬────────────────────────────────────┐
 │ ① Claude 앱     │ 누구나               │ 대화 · 글쓰기 · 문서 분석 · 리서치      │
 │ (웹·데스크톱·폰) │                     │ Projects · Artifacts · 커넥터 · 스킬   │
 ├────────────────┼─────────────────────┼────────────────────────────────────┤
 │ ② Claude Code   │ 개발자               │ 내 컴퓨터의 코드를 읽고 · 고치고 · 실행    │
 │ (터미널·IDE·웹)  │                     │ 테스트 돌리기 · 커밋 · PR              │
 ├────────────────┼─────────────────────┼────────────────────────────────────┤
 │ ③ Claude API    │ 서비스를 만드는 개발자   │ 내 앱 안에서 Claude 부르기 (17~21장)    │
 ├────────────────┼─────────────────────┼────────────────────────────────────┤
 │ ④ Agent SDK     │ 에이전트를 만드는 개발자 │ Claude Code 의 '두뇌+도구' 를 내 프로그램에 │
 └────────────────┴─────────────────────┴────────────────────────────────────┘
```

| 하고 싶은 일 | 추천 |
|---|---|
| 리포트 요약, 아이디어 회의, 공부 질문 | ① 앱 |
| 내 프로젝트에 기능 추가, 버그 잡기, 테스트 작성 | ② Claude Code |
| 우리 서비스에 AI 사서 넣기 | ③ API (이 과정 4부) |
| 사람 없이 돌아가는 코드 리뷰 봇, 자동화 에이전트 | ④ Agent SDK 또는 `claude -p` |

### Claude 앱에서 알아 두면 좋은 기능

| 기능 | 한 줄 설명 | 쓰임 |
|---|---|---|
| **Projects** | 자료 + 지시를 묶어 둔 작업 공간 | "AI 입문 공부방": 강의 파일을 올려 두고 계속 질문 |
| **Artifacts** | 대화 옆에 생기는 문서 · 코드 · 웹 페이지 | 바로 실행되는 작은 웹 앱, 표, 다이어그램 |
| **커넥터** | Google Drive · Notion · GitHub 등 연결 | "드라이브의 회의록 요약해 줘" |
| **스킬** | 특정 일을 잘하는 방법 묶음 (26장) | 엑셀 · 파워포인트 · PDF 만들기 |
| **리서치 · 웹 검색** | 여러 웹 페이지를 찾아 근거와 함께 정리 | 최신 정보 조사 |

---

## 2. Claude Code 시작하기

### 설치와 실행

```bash
# 설치 방법은 바뀔 수 있어요 → 공식 문서의 'Quickstart' 확인
curl -fsSL https://claude.ai/install.sh | bash     # macOS / Linux (네이티브 설치)

cd ~/Desktop/ai-beginner     # ⭐ 작업할 프로젝트 폴더에서
claude                       # 시작! (처음엔 로그인)
```

> ⭐ **반드시 프로젝트 폴더에서 시작하세요.** Claude Code 는 **시작한 폴더** 를 작업 공간으로 삼아요. 홈 폴더에서 시작하면 엉뚱한 파일을 볼 수 있어요.

### 첫 대화 예시

```
> 이 저장소 구조를 설명해 줘. 처음 공부하는 사람은 어디부터 보면 돼?
> examples/part0_math/m4_derivatives.py 를 실행하고, lr=1.0 을 추가하면 어떻게 될지 먼저 예상한 다음 확인해 줘
> tests 가 다 통과하는지 돌려 보고, 실패하면 원인을 찾아 줘
```

Claude Code 는 **파일 읽기 → 생각 → 명령 실행 → 결과 확인 → 고치기** 를 반복해요. 20장에서 만든 **에이전트 루프** 와 똑같은 구조예요 (도구 = 파일 읽기 · 쓰기 · 터미널).

### 꼭 알아야 할 조작

| 입력 | 뜻 |
|---|---|
| `@파일경로` | 그 파일을 대화에 붙이기 (`@강의/M4-미분.md 요약해 줘`) |
| `!명령` | 내가 직접 터미널 명령 실행, 결과가 대화에 들어감 (`!uv run pytest`) |
| `Esc` | Claude 가 하던 일 **멈추기** (방향이 이상하면 바로!) |
| `Shift + Tab` | **권한 모드** 바꾸기 (아래 §3) |
| `/` | 명령 목록 열기 |

### 자주 쓰는 슬래시 명령

| 명령 | 하는 일 |
|---|---|
| `/help` | 도움말 |
| `/init` | 프로젝트를 훑어보고 **CLAUDE.md 초안** 만들기 |
| `/clear` | 대화 비우기 (주제가 바뀔 때. 이전 대화가 섞이지 않게) |
| `/compact` | 긴 대화를 요약해서 줄이기 |
| `/model` | 모델 바꾸기 |
| `/memory` | CLAUDE.md · 기억 파일 편집 |
| `/permissions` | 허용 · 차단 규칙 보기/편집 |
| `/agents` · `/hooks` · `/mcp` · `/plugin` | 서브에이전트 · 훅 · MCP · 플러그인 관리 (§6~9) |

> 💡 **대화가 길어지면 품질이 떨어져요.** LLM 은 한 번에 볼 수 있는 양(컨텍스트, 15장)이 정해져 있어요. **작업 하나 = 대화 하나**, 끝나면 `/clear` 가 좋은 습관이에요.

---

## 3. ⭐ 권한 — Claude 가 마음대로 하지 못하게

Claude Code 는 **진짜 내 컴퓨터** 에서 명령을 실행해요. 그래서 기본적으로 파일을 고치거나 명령을 실행하기 전에 **물어봐요.**

```
Claude 가 실행하려는 명령: rm -rf outputs
  ❯ 1. Yes
    2. Yes, and don't ask again for this command
    3. No, and tell Claude what to do differently
```

| 모드 (`Shift+Tab` 으로 전환) | 뜻 | 언제 |
|---|---|---|
| 기본 | 고치기 · 실행 전마다 물어봄 | 처음, 중요한 프로젝트 |
| 편집 자동 허용 | 파일 수정은 묻지 않음 (명령 실행은 물어봄) | 믿을 만한 작업 흐름일 때 |
| ⭐ **Plan 모드** | **읽기만** 하고 계획을 세워 보여 줌. 승인하면 실행 | 큰 작업 시작 전 — **항상 추천** |

> ⭐ **Plan 모드 습관**: 큰 기능을 만들 때는 먼저 Plan 모드로 "어떻게 할지" 를 보고, 이상하면 그 단계에서 고쳐요. 코드를 다 짠 뒤에 방향을 바꾸는 것보다 훨씬 싸요. 23장의 "작게, 재고, 넓히기" 와 같은 생각이에요.

> 🛡️ **"don't ask again" 은 신중하게.** `uv run pytest` 같은 안전한 명령은 허용해 두면 편하지만, `rm`, `git push`, 배포 명령은 매번 확인하세요. 20장의 **승인(approve)** 과 같은 원리예요.

---

## 4. ⭐ CLAUDE.md — 프로젝트의 '신입 안내서'

새로운 팀원이 오면 "우리는 이렇게 일해요" 를 알려 주죠? **CLAUDE.md** 가 그 역할이에요. Claude Code 는 시작할 때 이 파일을 **자동으로 읽어요.**

이 저장소의 `CLAUDE.md`:

```markdown
# ai-beginner — Claude Code 가 읽는 프로젝트 안내

고등학생 대상 AI 입문 과정 저장소. 강의는 `강의/`, 예제는 `examples/`, 종합실습은 `library-ai/`.

## 명령
- 실행: `uv run <파일>` (pip·python 직접 쓰지 않기)
- 테스트: `uv run pytest` · 검사: `uv run ruff check . && uv run ruff format --check .`

## 규칙
- API 키는 코드·문서·커밋에 절대 넣지 않는다. 환경 변수 `ANTHROPIC_API_KEY` 로만.
- 4부 예제는 키가 없어도 돌아가야 한다 (`examples/part4_llm/llm.py` 의 FakeClaude).
- 강의 문서의 숫자는 예제를 실제로 실행한 출력과 맞춘다.
- 쉬운 말 · 비유 · 표 · 연습문제(정답은 `<details>`) 형식을 지킨다.
- 커밋 타입: feat / refactor / fix / hotfix / chore 만.
```

| 위치 | 범위 | 예 |
|---|---|---|
| `~/.claude/CLAUDE.md` | **나의 모든 프로젝트** | "답은 한국어로", "커밋 메시지 규칙" |
| `프로젝트/CLAUDE.md` | **이 프로젝트** (Git 에 올려 팀과 공유) | 실행 · 테스트 명령, 폴더 구조, 금지 사항 |
| `프로젝트/하위폴더/CLAUDE.md` | 그 폴더에서 작업할 때 | `library-ai/CLAUDE.md`: "FastAPI 앱, 포트는 8000" |

### 좋은 CLAUDE.md 쓰는 법

| ✅ 이렇게 | ❌ 이렇게 말고 |
|---|---|
| **명령을 정확히**: `uv run pytest` | "테스트를 잘 돌려 주세요" |
| **이유가 있는 규칙**: "키는 환경 변수로만 (Git 에 올라가면 유출)" | 이유 없는 규칙 수십 개 |
| **짧게** (한 화면) — 매번 다 읽히니까 토큰을 써요 | 프로젝트 역사, 회의록 전체 |
| 코드를 보면 알 수 **없는** 것 | 코드에 이미 있는 내용 반복 |
| Claude 가 **실제로 틀렸던 것** 을 추가 | 일어나지 않은 걱정 |

> 💡 `/init` 으로 초안을 만들고 → 쓰면서 Claude 가 실수할 때마다 **한 줄씩 보태는** 게 가장 좋은 방법이에요. CLAUDE.md 는 **살아 있는 문서** 예요.

---

## 5. 설정 파일 — `settings.json`

권한 규칙, 훅, 환경 변수 같은 **기계가 읽는 설정** 은 JSON 파일에 둬요.

| 파일 | 범위 | Git |
|---|---|---|
| `~/.claude/settings.json` | 나의 모든 프로젝트 | — |
| `.claude/settings.json` | 이 프로젝트 (팀 공유) | ✅ 올림 |
| `.claude/settings.local.json` | 이 프로젝트, 나만 | ❌ 안 올림 |

```json
{
  "permissions": {
    "allow": ["Bash(uv run pytest:*)", "Bash(uv run ruff:*)"],
    "deny": ["Read(./.env)", "Bash(git push:*)"]
  }
}
```

| 규칙 | 뜻 |
|---|---|
| `allow` | 묻지 않고 허용 |
| `deny` | 무조건 막기 (Claude 가 요청해도 실행 안 됨) |

> 💡 **CLAUDE.md 와 settings.json 의 차이**: CLAUDE.md 는 **부탁** ("~ 하지 마세요") — Claude 가 대부분 지키지만 100% 는 아니에요. settings.json 의 deny 와 훅은 **강제** — 프로그램이 막아요. **꼭 지켜야 하는 건 강제 쪽으로.**

---

## 6. ⭐ 훅(hook) — 정해진 순간에 내 스크립트 실행

> **훅 = "Claude 가 ○○ 할 때마다 이 스크립트를 실행해"** 라는 약속.

| 훅 이벤트 | 언제 | 쓰임 예 |
|---|---|---|
| `PreToolUse` | 도구를 쓰기 **직전** | 위험한 명령 **막기** |
| `PostToolUse` | 도구를 쓴 **직후** | 파일 고친 뒤 **자동 포맷** (`ruff format`) |
| `UserPromptSubmit` | 내가 메시지를 보낼 때 | 프롬프트에 정보 덧붙이기, 비밀 섞였는지 검사 |
| `Stop` | Claude 가 답을 끝낼 때 | 테스트 자동 실행, 알림 |
| `SessionStart` | 대화 시작 | 오늘 할 일 · 브랜치 정보 넣어 주기 |
| `Notification` | Claude 가 나를 부를 때 | 데스크톱 알림 |

### 만들어 보기: `.env` 와 `rm -rf` 를 막는 경비원

`examples/part5_ax/ch25_hook_guard.py` 의 핵심:

```python
RULES = [
    (r"(^|[\s/'\"])\.env\b", "비밀 파일(.env)은 읽거나 바꾸지 않아요"),
    (r"\brm\s+-[a-z]*r[a-z]*f|\brm\s+-[a-z]*f[a-z]*r", "rm -rf 는 사람이 직접 하세요"),
    (r"git\s+push\s+.*(--force|-f\b)", "강제 push 는 금지예요"),
    (r"sk-ant-[A-Za-z0-9_-]{8,}", "API 키처럼 보이는 문자열이 들어 있어요"),
]


def run_hook(raw: str) -> int:
    event = json.loads(raw)  # Claude Code 가 stdin 으로 보내 준 JSON
    reason = check(event)
    if reason:
        print(f"차단: {reason}", file=sys.stderr)  # 이 메시지가 Claude 에게 전달돼요
        return 2  # ⭐ exit 2 = 차단
    return 0  # exit 0 = 통과
```

| 종료 코드 | 결과 |
|---|---|
| `0` | 통과 — 그대로 실행 |
| `2` | **차단** — stderr 내용이 Claude 에게 전달돼서 Claude 가 다른 방법을 찾아요 |
| 그 밖 | 에러 표시만 하고 계속 진행 |

직접 실행하면 연습용 예시로 시험해요:

```
Bash  {"command": "uv run pytest"}                                 → ✅ 통과
Bash  {"command": "cat .env"}                                      → ⛔ 비밀 파일(.env)은 읽거나 바꾸지 않아요
Read  {"file_path": "/Users/me/project/.env"}                      → ⛔ 비밀 파일(.env)은 읽거나 바꾸지 않아요
Bash  {"command": "rm -rf outputs"}                                → ⛔ rm -rf 는 사람이 직접 하세요
Bash  {"command": "git push --force origin main"}                  → ⛔ 강제 push 는 금지예요
Write {"file_path": "a.py", "content": "KEY='sk-ant-abcdefgh1234   → ⛔ API 키처럼 보이는 문자열이 들어 있어요
Edit  {"file_path": "README.env.md", "new_string": "설명"}           → ✅ 통과
```

Claude Code 처럼 JSON 을 넣어서 시험:

```bash
echo '{"tool_name":"Bash","tool_input":{"command":"cat .env"}}' | uv run examples/part5_ax/ch25_hook_guard.py
echo $?      # 2
```

### 연결하기 — `.claude/settings.json`

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|Read|Edit|Write",
        "hooks": [
          { "type": "command", "command": "uv run examples/part5_ax/ch25_hook_guard.py" }
        ]
      }
    ]
  }
}
```

| 키 | 뜻 |
|---|---|
| `matcher` | 어떤 도구일 때 실행할지 (`|` 로 여러 개) |
| `command` | 실행할 명령 (stdin 으로 JSON 이 들어가요) |

> 💡 이 저장소에는 **일부러 연결해 두지 않았어요** (여러분의 Claude Code 를 마음대로 바꾸지 않도록). 직접 `.claude/settings.local.json` 에 넣어 보고, Claude 에게 "`.env` 파일 내용 보여 줘" 라고 해 보세요. 막히는 걸 볼 수 있어요.

> ⚠️ 훅은 **내 컴퓨터에서 내 권한으로** 실행돼요. 남이 만든 훅을 쓸 때는 코드를 꼭 읽어 보세요.

---

## 7. 커스텀 명령과 서브에이전트

### 커스텀 슬래시 명령 — 자주 하는 부탁을 버튼으로

`.claude/commands/check.md`:

```markdown
---
description: 테스트와 코드 검사를 돌리고 결과를 요약
allowed-tools: Bash(uv run pytest:*), Bash(uv run ruff:*)
---

1. `uv run ruff check .` 과 `uv run pytest -q` 를 실행해.
2. 실패가 있으면 원인을 한 줄씩 정리하고, 고치기 전에 나에게 물어봐.
```

→ Claude Code 에서 `/check` 라고 치면 실행돼요. (요즘은 이런 걸 **스킬(26장)** 로 만드는 경우가 많아요. 스킬도 `/이름` 으로 부를 수 있어요.)

### 서브에이전트 — 일을 나눠 맡는 전문가

> 큰 일을 할 때 Claude 가 **다른 Claude 에게 일부를 맡기는** 기능. 맡은 쪽은 **자기만의 깨끗한 대화창** 에서 일하고 **결과만** 돌려줘요.

`.claude/agents/test-writer.md`:

```markdown
---
name: test-writer
description: 새 예제 파일에 pytest 테스트를 작성할 때 사용
tools: Read, Grep, Glob, Write, Bash
---

너는 이 저장소의 테스트 작성 담당이야. tests/ 의 기존 스타일(가짜 서버, 연습 모드)을 따르고,
API 키 없이 돌아가는 테스트만 써. 다 쓰면 `uv run pytest` 로 통과를 확인해.
```

| 장점 | 이유 |
|---|---|
| 메인 대화가 **깨끗** 해요 | 수십 개 파일 탐색 기록이 메인에 안 쌓여요 |
| **역할 집중** | "테스트만", "리뷰만" 처럼 좁은 지시 |
| **도구 제한** | 리뷰 담당은 `Read` 만 → 실수로 고칠 일 없음 |

---

## 8. MCP — Claude 에 '외부 도구' 꽂기 🔌

> **MCP (Model Context Protocol)** = AI 와 외부 서비스를 잇는 **표준 콘센트**.
> 18장에서 도구(tool)를 우리가 직접 만들었죠? MCP 는 그런 도구를 **표준 모양으로 포장** 해서 어떤 AI 앱에든 꽂을 수 있게 한 거예요.

```
 Claude Code ──MCP──▶ GitHub 서버     (이슈 읽기, PR 만들기)
             ──MCP──▶ Notion 서버     (문서 읽기·쓰기)
             ──MCP──▶ Figma 서버      (디자인 → 코드)
             ──MCP──▶ 우리가 만든 도서관 서버 (search_books …)
```

```bash
claude mcp add --transport http 이름 https://서버주소/mcp     # 원격 서버
claude mcp add 이름 -- uv run my_server.py                    # 내 컴퓨터에서 실행하는 서버
claude mcp list                                               # 연결된 서버 보기
```

| 18장 tool use | MCP |
|---|---|
| 도구를 **내 앱 코드 안에** 정의 | 도구를 **별도 서버** 로 분리 |
| 그 앱에서만 사용 | Claude Code · Claude 앱 · 다른 AI 앱에서도 사용 |
| 직접 실행 루프를 짬 | 클라이언트(Claude Code 등)가 알아서 |

> 🛡️ MCP 서버는 **AI 에게 손발을 달아 주는 것** 이에요. 믿을 수 있는 서버만, 필요한 권한만 주세요. 외부 문서(웹 · 이슈 · 메일)를 읽어 오는 서버는 **프롬프트 인젝션** 통로가 될 수 있어요 (22장).

---

## 9. 플러그인 — 위의 것들을 한 상자에 📦

> **플러그인 = 스킬 + 명령 + 서브에이전트 + 훅 + MCP 서버를 묶은 설치 패키지.**

```
/plugin                     # 마켓플레이스에서 둘러보고 설치
```

예: `commit-commands` 플러그인을 설치하면 `/commit` (커밋 메시지 자동 작성) 같은 명령이 생겨요. 쓸 만한 플러그인과 스킬은 26장에서 정리해요.

---

## 10. 사람 없이 돌리기 — `claude -p`

```bash
claude -p "tests 폴더의 테스트 이름을 목록으로 정리해 줘"           # 한 번 묻고 끝
claude -p "이 diff 를 리뷰해 줘" --output-format json < changes.diff  # 결과를 JSON 으로
```

| 쓰임 | 예 |
|---|---|
| 스크립트 · CI 에서 | PR 이 올라오면 자동 1차 리뷰 |
| 정기 작업 | 매일 아침 에러 로그 요약 |
| 더 복잡하면 | **Agent SDK** 로 직접 프로그램 작성 (파이썬 `claude-agent-sdk`) |

> ⚠️ 사람 없이 돌릴수록 **권한을 좁게** 주세요. 읽기 전용 작업은 읽기 도구만.

---

## 11. 🧭 Claude Code 잘 쓰는 습관 7가지

| # | 습관 | 왜 |
|---|---|---|
| 1 | **프로젝트 폴더에서 시작** | 작업 범위를 분명히 |
| 2 | **큰 일은 Plan 모드부터** | 방향을 싸게 고쳐요 |
| 3 | **구체적으로 부탁** — 파일 · 함수 · 기대 결과 | "고쳐 줘" 보다 "`ch24` 의 `route` 가 urgent 를 먼저 보게 고치고 테스트 추가해 줘" (16장) |
| 4 | **검증 방법을 같이 말하기** — "pytest 통과까지" | 스스로 확인하며 고쳐요 |
| 5 | **Git 으로 저장점** — 작업 전 커밋 | 마음에 안 들면 되돌리기 |
| 6 | **작업 하나 = 대화 하나**, 끝나면 `/clear` | 컨텍스트가 섞이지 않게 |
| 7 | **결과를 읽고 이해하기** | AI 가 쓴 코드도 **내 이름으로 커밋** 돼요. 모르는 코드는 물어보기 |

> ⭐ **7번이 제일 중요해요.** Claude Code 는 공부를 대신해 주는 도구가 아니라 **공부를 빠르게 해 주는 도구** 예요. "왜 이렇게 했어?", "다른 방법은?", "이 줄이 없으면 어떻게 돼?" 를 계속 물어보세요.

---

## 😱 자주 하는 실수

| 실수 | 바로잡기 |
|---|---|
| 홈 폴더(`~`)에서 `claude` 실행 | 프로젝트 폴더로 `cd` 한 뒤 시작 |
| 모든 명령을 "don't ask again" | 위험한 명령(삭제 · push · 배포)은 매번 확인, 꼭 막을 건 deny · 훅 |
| `.env` 내용을 대화에 붙여 넣음 | 비밀은 대화에 넣지 않기. 훅 · deny 로 읽기 자체를 막기 |
| 한 대화에서 몇 시간 동안 여러 작업 | 작업마다 `/clear` |
| CLAUDE.md 에 수백 줄 | 짧게, 명령과 꼭 필요한 규칙만 |
| AI 가 만든 코드를 안 읽고 커밋 | `git diff` 로 확인, 테스트 통과 확인 |

---

## ✏️ 연습문제

**1.** 이 저장소에서 `claude` 를 실행하고 `/init` 을 해 보세요. 만들어진 초안과 기존 `CLAUDE.md` 를 비교해서 좋은 점 하나를 기존 파일에 보태 보세요.

<details>
<summary>정답 예시</summary>

`/init` 은 폴더 구조 · 명령을 자동으로 찾아 줘요. 예를 들어 "`library-ai` 실행: `uv run uvicorn app.main:app --app-dir library-ai`" 같은 줄이 있으면 보태요. 반대로 코드만 보면 알 수 있는 긴 설명은 빼요.
</details>

**2.** `ch25_hook_guard.py` 에 규칙을 하나 추가하세요: `git commit` 메시지에 `style:` 이 있으면 막기 (이 저장소 커밋 규칙). 어떻게 시험할까요?

<details>
<summary>정답 보기</summary>

`RULES` 목록에 한 줄 추가:
```python
RULES.append((r"git\s+commit\b.*\bstyle:", "커밋 타입은 feat/refactor/fix/hotfix/chore 만 써요"))
```
시험:
```bash
echo '{"tool_name":"Bash","tool_input":{"command":"git commit -m \"style: 공백\""}}' \
  | uv run examples/part5_ax/ch25_hook_guard.py; echo $?    # 2
```
`demo()` 의 `samples` 에도 하나 넣어 두면 좋아요. 테스트(`tests/test_ax_and_skills.py`)에 추가하면 더 좋고요.
</details>

**3.** 다음 중 무엇을 CLAUDE.md 에, 무엇을 settings.json(deny/훅)에 둘까요? ① "답은 쉬운 한국어로" ② "`.env` 는 절대 읽지 않기" ③ "테스트 명령은 `uv run pytest`" ④ "`git push --force` 금지"

<details>
<summary>정답 보기</summary>

① ③ → **CLAUDE.md** (부탁 · 정보). ② ④ → **settings.json deny 또는 훅** (반드시 지켜야 하는 것 = 강제). ②는 CLAUDE.md 에도 이유와 함께 적어 두면 Claude 가 애초에 시도하지 않아서 더 좋아요.
</details>

---

## ✅ 정리
- Claude 쓰는 길: **① 앱 ② Claude Code ③ API ④ Agent SDK**
- Claude Code = **내 컴퓨터에서 도는 코딩 에이전트** (20장 루프 + 파일 · 터미널 도구)
- **프로젝트 폴더에서 시작, 큰 일은 Plan 모드, 작업마다 `/clear`**
- ⭐ **CLAUDE.md** = 부탁 (짧게, 명령 + 꼭 필요한 규칙) / **settings.json · 훅** = 강제
- **훅**: `PreToolUse` 에서 **exit 2 = 차단**, stderr 가 Claude 에게 전달
- **커스텀 명령** = 자주 하는 부탁, **서브에이전트** = 깨끗한 창의 전문가, **MCP** = 외부 도구 표준 콘센트, **플러그인** = 묶음 패키지
- AI 가 쓴 코드도 **내가 읽고 이해하고 책임** 져요

---

👈 이전: [24. 업무 자동화 파이프라인](24-업무자동화파이프라인.md) · 👉 다음: [26. Claude 스킬](26-Claude스킬.md)
