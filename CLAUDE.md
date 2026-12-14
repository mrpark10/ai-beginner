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
