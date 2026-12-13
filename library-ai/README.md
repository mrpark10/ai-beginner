# 📚 AI 사서 (library-ai)

ai-beginner **99장 종합실습** 의 완성 코드예요. 설명은 [강의/99-종합실습.md](../강의/99-종합실습.md).

```bash
# ai-beginner 폴더에서
uv run uvicorn app.main:app --app-dir library-ai --reload --port 8000   # http://localhost:8000
uv run pytest library-ai/tests -v
```

| 환경 변수 | 없으면 |
|---|---|
| `ANTHROPIC_API_KEY` | 연습 모드 (가짜 Claude) |
| `BOOK_API_URL` (예: `http://localhost:8089/lesson5/books`) | 메모리 책 저장소 |
| `CLAUDE_MODEL` | `claude-opus-5-5` |
