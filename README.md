# 🤖 ai-beginner — AI 입문 (파이썬 · 머신러닝 · 딥러닝 · LLM)

**AI 를 만드는 법**(머신러닝·딥러닝)과 **AI 를 쓰는 법**(Claude API·RAG·에이전트)을 처음부터 배우는 과정이에요.
마지막엔 둘을 합쳐 **📚 AI 사서** 웹 서비스를 만들어요.

| 저장소 | 내용 |
|---|---|
| [spring-boot-beginner](https://github.com/mrpark10/spring-boot-beginner) | 자바 · 스프링 백엔드 (AI 사서가 부르는 **책 API**) |
| [frontend-beginner](https://github.com/mrpark10/frontend-beginner) | HTML · CSS · JS · React |
| [mobile-beginner](https://github.com/mrpark10/mobile-beginner) | Flutter · Android · iOS · React Native |
| **ai-beginner** (여기) | 파이썬 · ML · 딥러닝 · LLM |

---

## 🚀 시작하기

```bash
bash scripts/setup-macos.sh          # uv 설치 → 패키지 설치 → 확인 → 테스트
# 또는
uv sync
uv run examples/part1_python/ch04_numpy.py
```

📖 [강의/00-커리큘럼](강의/00-커리큘럼.md) 부터 읽으세요.

> 🔑 **API 키가 없어도 전부 실행돼요.** 4부(LLM) 예제와 AI 사서는 키가 없으면 자동으로 **연습 모드(가짜 Claude)** 로 돌아가요. 키는 [02장](강의/02-개발환경.md) 을 보고 환경 변수로만 넣으세요.

---

## 🗺️ 과정 구성

| 부 | 장 | 예제 |
|---|---|---|
| — | 01 AI 란 무엇인가 · 02 개발 환경 | — |
| **🧮 수학 트랙** | M0 지도·기호 · M1 함수 · M2 벡터 · M3 행렬 · M4 미분 · M5 확률 · M6 통계·정보 | `examples/part0_math/` |
| **1부 파이썬과 데이터** | 03 파이썬 · 04 NumPy · 05 Pandas · 06 시각화 | `examples/part1_python/` |
| **2부 머신러닝** | 07 ML 흐름 · 08 회귀 · 09 분류 · 10 모델 개선 | `examples/part2_ml/` |
| **3부 딥러닝** | 11 신경망 원리 · 12 PyTorch · 13 CNN · 14 텍스트·임베딩 | `examples/part3_dl/` |
| **4부 LLM 활용** | 15 LLM 원리 · 16 프롬프트 · 17 Claude API · 18 도구 사용 · 19 RAG · 20 에이전트 · 21 AI 서비스 · 22 윤리·안전·비용 | `examples/part4_llm/` |
| **5부 AX · Claude 활용** | 23 AX 란 무엇인가 · 24 업무 자동화 파이프라인 · 25 Claude 제품 · Claude Code · 26 Claude 스킬 | `examples/part5_ax/`, `.claude/skills/` |
| 부록 | 97 한 장 요약 · 98 용어 사전 · **99 종합실습 (AI 사서)** | `library-ai/` |

각 장은 **🎯 목표 → 설명(비유·표·그림·코드) → 😱 자주 하는 실수 → ✏️ 연습문제(정답 접기) → ✅ 정리** 순서예요.

---

## 📁 폴더 구조

```
ai-beginner/
├── 강의/                    00 ~ 26 · M0 ~ M6(수학) · 97 · 98 · 99
├── data/
│   ├── ax_tasks.csv         도서부 업무 10개 (23장 AX 판정)
│   ├── suggestions.csv      건의함 쪽지 30개 + 정답 (24장)
│   ├── books.csv            책 30권 (제목·저자·장르·쪽수·평점·소개) — 가상의 책
│   ├── loans.csv            대출 기록 600건 (규칙이 숨어 있는 가짜 데이터)
│   └── library_guide.md     도서관 이용 안내 (RAG 문서)
├── examples/
│   ├── common.py            경로 · 한글 폰트 도우미
│   ├── part0_math/          m1 ~ m6 (수학을 코드로)
│   ├── part1_python/        ch03 ~ ch06
│   ├── part2_ml/            ch07 ~ ch10
│   ├── part3_dl/            ch11 ~ ch14
│   ├── part4_llm/           ch15 ~ ch20 + llm.py(진짜/가짜 Claude) + library_tools.py
│   └── part5_ax/            ch23 AX 계획 · ch24 자동화 파이프라인 · ch25 훅 · ch26 스킬 검사
├── .claude/skills/          이 저장소용 Claude 스킬 (ai-quiz · loan-report) — 26장
├── CLAUDE.md                Claude Code 가 읽는 프로젝트 안내 — 25장
├── library-ai/              99장 AI 사서 (FastAPI + 채팅 화면)
├── homework/                📝 빈 과제 파일 9개 + grade/ 채점기 — 과제하는법.md
├── tests/                   예제 실행 · 진짜 SDK + 가짜 Claude 서버 · RAG 품질
├── docs/images/             강의에 쓰는 그래프
├── scripts/                 setup-macos.sh · make_loans.py
└── pyproject.toml · uv.lock
```

## 🧪 테스트

```bash
uv run pytest          # 모든 예제 실행 + Claude API 요청 모양 + RAG 적중률 + AI 사서 API + 훅·스킬 검사
uv run ruff check .    # 코드 검사
```

### 📝 과제 + 자동 채점
강의 연습문제를 직접 코드로 푸는 **빈 과제 파일 9개** (수학 · 파이썬 · NumPy · Pandas · 머신러닝 · 신경망 · PyTorch · 도구 사용 · RAG).
```bash
uv run pytest homework -k hw04   # 과제 4 만 채점 (평소 uv run pytest 에는 안 섞여요)
```
→ **[과제 하는 법](과제하는법.md)**

## 🔌 AI 사서 + 스프링 서버

```bash
# spring-boot-beginner 에서
./gradlew bootRun --args='--server.port=8089'
# ai-beginner 에서
BOOK_API_URL=http://localhost:8089/lesson5/books uv run uvicorn app.main:app --app-dir library-ai --port 8000
# → http://localhost:8000
```

모바일·프론트 과정의 도서관 앱과 **같은 책 API** 를 써요.
